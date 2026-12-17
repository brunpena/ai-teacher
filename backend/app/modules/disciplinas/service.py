"""Disciplinas, professores, código e senha de acesso, matrículas e tutor.

UC-09, UC-10, UC-12, UC-17, UC-24, RF-13, RF-14, RF-15, RF-19, RF-20, RF-28, RF-44,
RF-45, RN-02, RN-03, RN-10, RN-11, RN-14, RN-16.

Outros módulos (materiais, chat, estatisticas) usam os métodos da seção
"Para outros módulos" para obter a disciplina já com a regra de acesso aplicada.
"""

import asyncio
import uuid
from datetime import UTC, datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_limits
from app.core.exceptions import (
    AppError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    TooManyRequestsError,
)
from app.core.rate_limit import limpar_falhas, registrar_falha, tentativas_esgotadas
from app.core.security import hash_ficticio, hash_senha, verificar_senha
from app.core.tenancy import Tenant
from app.modules.disciplinas.models import Disciplina, DisciplinaProfessor, Matricula, Tutor
from app.modules.disciplinas.policies import (
    codigo_acesso_valido,
    garantir_matricula_ativa,
    garantir_nao_arquivada,
    garantir_pode_gerenciar,
    garantir_pode_ver,
    garantir_professor_da_disciplina,
    gerar_codigo_acesso,
    gerar_senha_acesso,
    motivo_para_nao_matricular,
    normalizar_codigo_acesso,
    pode_gerenciar,
    tutor_liberado,
)
from app.modules.disciplinas.repository import DisciplinaRepository
from app.modules.disciplinas.schemas import (
    AcessoAtualizar,
    AcessoOut,
    DisciplinaAtualizar,
    DisciplinaCriada,
    DisciplinaCriar,
    DisciplinaDetalhe,
    DisciplinaOut,
    ProfessorOut,
    SenhaAcessoOut,
    TutorConfigurar,
    TutorOut,
)
from app.modules.escolas.service import EscolaService

ESCOPO_CODIGO = "codigo"  # contador de tentativas erradas de código e senha (RN-16)
MSG_CODIGO_INVALIDO = "Código ou senha da disciplina incorretos."
AVISO_TUTOR_SEM_MATERIAL = (
    "Configuração salva. O tutor só será liberado aos alunos quando a disciplina tiver"
    " ao menos um material pronto."
)


class DisciplinaService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = DisciplinaRepository(db)
        self.escolas = EscolaService(db)

    def _materiais(self):
        # Import tardio: o módulo materiais importa este service no topo
        from app.modules.materiais.service import MaterialService

        return MaterialService(self.db)

    # =====================================================================
    # Para outros módulos (materiais, chat, estatisticas)
    # =====================================================================

    async def obter_para_ver(self, tenant: Tenant, disciplina_id: uuid.UUID) -> Disciplina:
        """Admin: qualquer uma da escola. Professor: atribuído. Aluno: matrícula ativa."""
        disciplina = await self._obter(disciplina_id)
        professores = await self.repository.ids_professores(disciplina_id)
        matricula = (
            await self.repository.obter_matricula(disciplina_id, tenant.usuario_id)
            if tenant.papel == "aluno"
            else None
        )
        garantir_pode_ver(tenant, professores, matricula)
        return disciplina

    async def obter_para_gerenciar(self, tenant: Tenant, disciplina_id: uuid.UUID) -> Disciplina:
        """Admin da escola ou professor atribuído (ver materiais, painel, alunos, acesso)."""
        disciplina = await self._obter(disciplina_id)
        garantir_pode_gerenciar(tenant, await self.repository.ids_professores(disciplina_id))
        return disciplina

    async def obter_para_professor(self, tenant: Tenant, disciplina_id: uuid.UUID) -> Disciplina:
        """Só o professor atribuído (configurar e testar o tutor, enviar e remover material)."""
        disciplina = await self._obter(disciplina_id)
        garantir_professor_da_disciplina(tenant, await self.repository.ids_professores(disciplina_id))
        return disciplina

    async def obter_para_aluno(self, tenant: Tenant, disciplina_id: uuid.UUID) -> Disciplina:
        """Aluno com matrícula ativa (RN-02). Vale também para disciplina arquivada (ler o histórico)."""
        disciplina = await self._obter(disciplina_id)
        garantir_matricula_ativa(tenant, await self.repository.obter_matricula(disciplina_id, tenant.usuario_id))
        return disciplina

    async def obter_para_perguntar(self, tenant: Tenant, disciplina_id: uuid.UUID) -> Disciplina:
        """Aluno pode mandar pergunta nova: matrícula ativa, não arquivada e tutor liberado."""
        disciplina = await self.obter_para_aluno(tenant, disciplina_id)
        garantir_nao_arquivada(disciplina)
        await self.garantir_tutor_liberado(disciplina_id)
        return disciplina

    @staticmethod
    def garantir_aberta(disciplina: Disciplina) -> None:
        """RN-11: arquivada é somente leitura (409 DISCIPLINA_ARQUIVADA)."""
        garantir_nao_arquivada(disciplina)

    async def tutor_liberado(self, disciplina_id: uuid.UUID) -> bool:
        """RN-10: ao menos um material pronto."""
        return await self._materiais().disciplina_tem_material_pronto(disciplina_id)

    async def garantir_tutor_liberado(self, disciplina_id: uuid.UUID) -> None:
        if not await self.tutor_liberado(disciplina_id):
            raise ConflictError(
                "O tutor desta disciplina ainda não foi liberado: falta o professor enviar o material.",
                code="TUTOR_NAO_LIBERADO",
            )

    async def obter_tutor(self, disciplina_id: uuid.UUID) -> Tutor:
        """Configuração do tutor. Não confere permissão: chame depois de um `obter_para_*`."""
        tutor = await self.repository.obter_tutor(disciplina_id)
        if tutor is None:  # toda disciplina nasce com tutor; isto só cobre dado antigo
            disciplina = await self._obter(disciplina_id)
            tutor = Tutor(
                disciplina_id=disciplina.id, escola_id=disciplina.escola_id, nome=_nome_padrao_tutor(disciplina)
            )
            await self.repository.adicionar(tutor)
        return tutor

    async def ids_professores(self, disciplina_id: uuid.UUID) -> set[uuid.UUID]:
        return await self.repository.ids_professores(disciplina_id)

    async def ids_visiveis(self, tenant: Tenant) -> list[uuid.UUID] | None:
        """Disciplinas que o usuário enxerga. None = todas da escola (admin)."""
        if tenant.papel == "admin":
            return None
        if tenant.papel == "professor":
            return await self.repository.ids_disciplinas_do_professor(tenant.usuario_id)
        return await self.repository.ids_disciplinas_matriculado(tenant.usuario_id)

    async def listar_arquivadas_antes(self, corte: datetime) -> list[Disciplina]:
        """Arquivadas antes de `corte` (RN-17). Sob RLS, só as da escola ativa da sessão."""
        return await self.repository.listar_arquivadas_antes(corte)

    # =====================================================================
    # Disciplinas (UC-09, UC-17, RF-13, RF-28)
    # =====================================================================

    async def listar(
        self, tenant: Tenant, arquivada: bool | None, com_professores: bool = False
    ) -> list[DisciplinaOut]:
        disciplinas = await self.repository.listar(arquivada, await self.ids_visiveis(tenant))
        linhas = await self._montar(tenant, disciplinas)
        if com_professores:
            await self._com_professores(tenant, linhas)
        return linhas

    async def contar_ativas(self) -> int:
        """Disciplinas não arquivadas da escola ativa (RLS), para a visão geral do admin."""
        return await self.repository.contar(arquivada=False)

    async def detalhar(self, tenant: Tenant, disciplina_id: uuid.UUID) -> DisciplinaDetalhe:
        disciplina = await self.obter_para_ver(tenant, disciplina_id)
        return await self._detalhe(tenant, disciplina)

    async def criar(self, tenant: Tenant, dados: DisciplinaCriar) -> DisciplinaCriada:
        """Cria com código de acesso único na escola, senha gerada e tutor padrão (RF-15, RF-19)."""
        codigo_acesso = await self._codigo_livre(dados.nome)
        senha = gerar_senha_acesso(get_limits().senha_disciplina_caracteres)
        disciplina = Disciplina(
            **dados.model_dump(),
            escola_id=tenant.escola_id,
            codigo_acesso=codigo_acesso,
            senha_acesso_hash=await asyncio.to_thread(hash_senha, senha),
            criado_por=tenant.usuario_id,
        )
        try:
            await self.repository.adicionar(disciplina)
            await self.repository.adicionar(
                Tutor(
                    disciplina_id=disciplina.id,
                    escola_id=tenant.escola_id,
                    nome=_nome_padrao_tutor(disciplina),
                )
            )
        except IntegrityError as exc:
            await self.repository.rollback()
            raise _conflito_de_disciplina(exc) from exc
        await self.repository.commit()
        detalhe = await self._detalhe(tenant, disciplina)
        return DisciplinaCriada(**detalhe.model_dump(), senha_acesso=senha)

    async def atualizar(
        self, tenant: Tenant, disciplina_id: uuid.UUID, dados: DisciplinaAtualizar
    ) -> DisciplinaDetalhe:
        disciplina = await self._obter(disciplina_id, travar=True)
        garantir_nao_arquivada(disciplina)
        campos = dados.model_dump(exclude_unset=True)
        if "nome" in campos and not campos["nome"]:
            raise AppError("Informe o nome da disciplina.", code="NOME_OBRIGATORIO")
        for campo, valor in campos.items():
            setattr(disciplina, campo, valor)
        try:
            await self.repository.flush()
        except IntegrityError as exc:
            await self.repository.rollback()
            raise _conflito_de_disciplina(exc) from exc
        await self.repository.commit()
        return await self._detalhe(tenant, disciplina)

    async def arquivar(self, tenant: Tenant, disciplina_id: uuid.UUID) -> DisciplinaDetalhe:
        """RN-11: fica somente leitura. A retenção das conversas conta a partir daqui (RN-17)."""
        disciplina = await self._obter(disciplina_id, travar=True)
        if not disciplina.arquivada:
            disciplina.arquivada = True
            disciplina.arquivada_em = datetime.now(UTC)
            await self.repository.commit()
        return await self._detalhe(tenant, disciplina)

    async def desarquivar(self, tenant: Tenant, disciplina_id: uuid.UUID) -> DisciplinaDetalhe:
        disciplina = await self._obter(disciplina_id, travar=True)
        if disciplina.arquivada:
            disciplina.arquivada = False
            disciplina.arquivada_em = None
            await self.repository.commit()
        return await self._detalhe(tenant, disciplina)

    # ---------- Professores (RF-14) ----------

    async def atribuir_professor(
        self, tenant: Tenant, disciplina_id: uuid.UUID, usuario_id: uuid.UUID
    ) -> list[ProfessorOut]:
        """Só membro ativo com papel professor nesta escola. Atribuir de novo não muda nada."""
        disciplina = await self._obter(disciplina_id, travar=True)
        vinculo = await self.escolas.obter_vinculo(tenant.escola_id, usuario_id)
        if vinculo is None or not vinculo.ativo or vinculo.papel != "professor":
            raise AppError(
                "Só é possível atribuir um professor ativo desta escola.", code="NAO_E_PROFESSOR_DA_ESCOLA"
            )
        if await self.repository.obter_atribuicao(disciplina.id, usuario_id) is None:
            await self.repository.adicionar(
                DisciplinaProfessor(disciplina_id=disciplina.id, usuario_id=usuario_id, escola_id=tenant.escola_id)
            )
            await self.repository.commit()
        return await self._professores(disciplina.id, com_email=True)

    async def remover_professor(
        self, tenant: Tenant, disciplina_id: uuid.UUID, usuario_id: uuid.UUID
    ) -> list[ProfessorOut]:
        disciplina = await self._obter(disciplina_id, travar=True)
        atribuicao = await self.repository.obter_atribuicao(disciplina.id, usuario_id)
        if atribuicao is None:
            raise NotFoundError("Este professor não está nesta disciplina.", code="PROFESSOR_NAO_ATRIBUIDO")
        await self.repository.remover(atribuicao)
        await self.repository.commit()
        return await self._professores(disciplina.id, com_email=True)

    # =====================================================================
    # Código e senha de acesso (UC-10, RF-15, RF-45)
    # =====================================================================

    async def ver_acesso(self, tenant: Tenant, disciplina_id: uuid.UUID) -> AcessoOut:
        return _acesso_out(await self.obter_para_gerenciar(tenant, disciplina_id))

    async def atualizar_acesso(
        self, tenant: Tenant, disciplina_id: uuid.UUID, dados: AcessoAtualizar
    ) -> AcessoOut:
        """Troca o código e abre ou fecha novas entradas. Quem já entrou continua (RN-16)."""
        disciplina = await self._obter_para_gerenciar_travada(tenant, disciplina_id)
        garantir_nao_arquivada(disciplina)
        if dados.codigo_acesso is not None:
            codigo = normalizar_codigo_acesso(dados.codigo_acesso)
            if not codigo_acesso_valido(codigo):
                raise AppError(
                    "Use de 3 a 20 caracteres: letras sem acento, números e hífen (ex.: LP-2027-1).",
                    code="CODIGO_FORMATO_INVALIDO",
                )
            if await self.repository.codigo_acesso_em_uso(codigo, exceto=disciplina.id):
                raise ConflictError("Já existe uma disciplina com este código nesta escola.", code="CODIGO_EM_USO")
            disciplina.codigo_acesso = codigo
        if dados.entradas_abertas is not None:
            disciplina.entradas_abertas = dados.entradas_abertas
        try:
            await self.repository.flush()
        except IntegrityError as exc:
            await self.repository.rollback()
            raise ConflictError(
                "Já existe uma disciplina com este código nesta escola.", code="CODIGO_EM_USO"
            ) from exc
        await self.repository.commit()
        return _acesso_out(disciplina)

    async def trocar_senha(
        self, tenant: Tenant, disciplina_id: uuid.UUID, senha: str | None
    ) -> SenhaAcessoOut:
        """Gera (ou define) a senha nova. Ela só volta nesta resposta; quem já entrou continua (RN-16)."""
        disciplina = await self._obter_para_gerenciar_travada(tenant, disciplina_id)
        garantir_nao_arquivada(disciplina)
        minimo = get_limits().senha_disciplina_caracteres
        if senha is None:
            senha = gerar_senha_acesso(minimo)
        elif len(senha) < minimo:
            raise AppError(f"A senha precisa ter pelo menos {minimo} caracteres.", code="SENHA_CURTA")
        disciplina.senha_acesso_hash = await asyncio.to_thread(hash_senha, senha)
        await self.repository.commit()
        return SenhaAcessoOut(**_acesso_out(disciplina).model_dump(), senha_acesso=senha)

    # =====================================================================
    # Entrar com código e senha (UC-24, RF-44, RN-16)
    # =====================================================================

    async def entrar(self, tenant: Tenant, codigo: str, senha: str, ip: str | None) -> DisciplinaOut:
        """Aluno já logado na escola entra numa disciplina. Já matriculado: não muda nada."""
        disciplina = await self.conferir_codigo(codigo, senha, (str(tenant.usuario_id), ip or "sem-ip"))
        await self.matricular(disciplina, tenant.usuario_id)
        await self.repository.commit()
        return (await self._montar(tenant, [disciplina]))[0]

    async def conferir_codigo(self, codigo: str, senha: str, chave: tuple[str, ...]) -> Disciplina:
        """Disciplina da escola ativa da sessão com este código e senha, ou erro genérico.

        Cada erro conta no limite de `TENTATIVAS_CODIGO_POR_MINUTO` para a chave
        (usuário ou e-mail, e IP). Usado também pela rota pública do módulo auth,
        que prende a sessão à escola do subdomínio antes de chamar.
        """
        limits = get_limits()
        if await tentativas_esgotadas(ESCOPO_CODIGO, chave, limits.tentativas_codigo_por_minuto):
            raise TooManyRequestsError(
                "Muitas tentativas com código e senha. Aguarde um minuto e tente de novo.",
                code="CODIGO_BLOQUEADO",
            )
        disciplina = await self.repository.obter_por_codigo_acesso(normalizar_codigo_acesso(codigo))
        senha_hash = disciplina.senha_acesso_hash if disciplina else None
        confere = await asyncio.to_thread(verificar_senha, senha, senha_hash or hash_ficticio())
        if disciplina is None or senha_hash is None or not confere:
            await registrar_falha(ESCOPO_CODIGO, chave, limits.janela_tentativas_segundos)
            raise AppError(MSG_CODIGO_INVALIDO, code="CODIGO_INVALIDO")
        await limpar_falhas(ESCOPO_CODIGO, chave)
        return disciplina

    async def matricular(self, disciplina: Disciplina, usuario_id: uuid.UUID) -> Matricula:
        """Matrícula ativa do usuário na disciplina. Sem commit (quem chama fecha a transação).

        Já matriculado: devolve a matrícula. Removido pelo professor: não volta
        sozinho (MATRICULA_REMOVIDA). Disciplina arquivada ou com entradas fechadas
        não aceita matrícula nova.
        """
        matricula = await self.repository.obter_matricula(disciplina.id, usuario_id, travar=True)
        if matricula is not None:
            if matricula.ativa:
                return matricula
            raise ForbiddenError(
                "Você foi removido desta disciplina. Fale com o professor para voltar.",
                code="MATRICULA_REMOVIDA",
            )
        motivo = motivo_para_nao_matricular(disciplina)
        if motivo == "DISCIPLINA_ARQUIVADA":
            raise ConflictError("Esta disciplina está arquivada e não aceita novas entradas.", code=motivo)
        if motivo == "ENTRADAS_FECHADAS":
            raise ForbiddenError(
                "Esta disciplina não está aceitando novas entradas. Fale com o professor.", code=motivo
            )
        matricula = Matricula(disciplina_id=disciplina.id, usuario_id=usuario_id, escola_id=disciplina.escola_id)
        try:
            await self.repository.adicionar(matricula)
        except IntegrityError as exc:  # duas entradas ao mesmo tempo
            raise ConflictError("Sua entrada já está sendo registrada. Tente de novo.", code="MATRICULA_EM_ANDAMENTO") from exc
        return matricula

    # =====================================================================
    # Alunos da disciplina (RF-45, RN-02)
    # =====================================================================

    async def listar_alunos(self, tenant: Tenant, disciplina_id: uuid.UUID, ativa: bool | None) -> list:
        await self.obter_para_gerenciar(tenant, disciplina_id)
        return await self.repository.listar_alunos(disciplina_id, ativa)

    async def remover_aluno(self, tenant: Tenant, disciplina_id: uuid.UUID, usuario_id: uuid.UUID):
        """O aluno perde o acesso ao chat; as conversas continuam guardadas (RN-02)."""
        await self.obter_para_gerenciar(tenant, disciplina_id)
        matricula = await self._matricula_ou_404(disciplina_id, usuario_id)
        if matricula.ativa:
            matricula.ativa = False
            matricula.removida_em = datetime.now(UTC)
            await self.repository.commit()
        return await self._aluno_na_lista(disciplina_id, usuario_id)

    async def readmitir_aluno(self, tenant: Tenant, disciplina_id: uuid.UUID, usuario_id: uuid.UUID):
        await self.obter_para_gerenciar(tenant, disciplina_id)
        matricula = await self._matricula_ou_404(disciplina_id, usuario_id)
        if not matricula.ativa:
            matricula.ativa = True
            matricula.removida_em = None
            await self.repository.commit()
        return await self._aluno_na_lista(disciplina_id, usuario_id)

    # =====================================================================
    # Tutor (UC-12, RF-19, RF-20, RN-10)
    # =====================================================================

    async def ver_tutor(self, tenant: Tenant, disciplina_id: uuid.UUID) -> TutorOut:
        await self.obter_para_gerenciar(tenant, disciplina_id)
        return await self._tutor_out(await self.obter_tutor(disciplina_id))

    async def configurar_tutor(
        self, tenant: Tenant, disciplina_id: uuid.UUID, dados: TutorConfigurar
    ) -> TutorOut:
        """Vale para a próxima mensagem de qualquer aluno. Sem material pronto, salva e avisa."""
        disciplina = await self.obter_para_professor(tenant, disciplina_id)
        garantir_nao_arquivada(disciplina)
        maximo = get_limits().max_caracteres_instrucoes_tutor
        if len(dados.instrucoes) > maximo:
            raise AppError(
                f"As instruções podem ter no máximo {maximo} caracteres.", code="INSTRUCOES_LONGAS"
            )
        tutor = await self.obter_tutor(disciplina_id)
        tutor.nome = dados.nome
        tutor.instrucoes = dados.instrucoes
        tutor.nivel_ajuda = dados.nivel_ajuda
        tutor.nao_resolver_provas = dados.nao_resolver_provas
        tutor.atualizado_em = datetime.now(UTC)
        await self.repository.commit()
        return await self._tutor_out(tutor)

    # =====================================================================
    # Internos
    # =====================================================================

    async def _obter(self, disciplina_id: uuid.UUID, travar: bool = False) -> Disciplina:
        disciplina = await self.repository.obter(disciplina_id, travar=travar)
        if disciplina is None:  # de outra escola também cai aqui: o RLS esconde
            raise NotFoundError("Disciplina não encontrada.", code="DISCIPLINA_NAO_ENCONTRADA")
        return disciplina

    async def _obter_para_gerenciar_travada(self, tenant: Tenant, disciplina_id: uuid.UUID) -> Disciplina:
        disciplina = await self._obter(disciplina_id, travar=True)
        garantir_pode_gerenciar(tenant, await self.repository.ids_professores(disciplina_id))
        return disciplina

    async def _codigo_livre(self, nome: str) -> str:
        """Código gerado que ainda não existe na escola. O espaço de sufixos torna colisão rara."""
        while True:
            codigo = gerar_codigo_acesso(nome)
            if not await self.repository.codigo_acesso_em_uso(codigo):
                return codigo

    async def _matricula_ou_404(self, disciplina_id: uuid.UUID, usuario_id: uuid.UUID) -> Matricula:
        matricula = await self.repository.obter_matricula(disciplina_id, usuario_id, travar=True)
        if matricula is None:
            raise NotFoundError("Aluno não encontrado nesta disciplina.", code="MATRICULA_NAO_ENCONTRADA")
        return matricula

    async def _aluno_na_lista(self, disciplina_id: uuid.UUID, usuario_id: uuid.UUID):
        for linha in await self.repository.listar_alunos(disciplina_id, None):
            if linha.usuario_id == usuario_id:
                return linha
        raise NotFoundError("Aluno não encontrado nesta disciplina.", code="MATRICULA_NAO_ENCONTRADA")

    async def _professores(self, disciplina_id: uuid.UUID, com_email: bool) -> list[ProfessorOut]:
        return [
            ProfessorOut(usuario_id=linha.id, nome=linha.nome, email=linha.email if com_email else None)
            for linha in await self.repository.listar_professores([disciplina_id])
        ]

    async def _com_professores(self, tenant: Tenant, linhas: list[DisciplinaOut]) -> None:
        """Professores de todas as linhas numa consulta só. E-mail como no detalhe: só para quem gerencia."""
        por_disciplina: dict[uuid.UUID, list] = {linha.id: [] for linha in linhas}
        for p in await self.repository.listar_professores(list(por_disciplina)):
            por_disciplina[p.disciplina_id].append(p)
        for linha in linhas:
            professores = por_disciplina[linha.id]
            gerente = pode_gerenciar(tenant, {p.id for p in professores})
            linha.professores = [
                ProfessorOut(usuario_id=p.id, nome=p.nome, email=p.email if gerente else None)
                for p in professores
            ]

    async def _montar(self, tenant: Tenant, disciplinas: list[Disciplina]) -> list[DisciplinaOut]:
        """Linhas da lista com tutor e liberação. Código de acesso só para quem gerencia."""
        ids = [d.id for d in disciplinas]
        prontos = await self._materiais().contar_prontos_por_disciplina(ids)
        nomes = await self.repository.nomes_tutores(ids)
        gerente = tenant.papel in ("admin", "professor")
        return [
            DisciplinaOut(
                id=d.id,
                nome=d.nome,
                codigo=d.codigo,
                periodo=d.periodo,
                descricao=d.descricao,
                arquivada=d.arquivada,
                arquivada_em=d.arquivada_em,
                criado_em=d.criado_em,
                tutor_nome=nomes.get(d.id),
                tutor_liberado=tutor_liberado(prontos.get(d.id, 0)),
                codigo_acesso=d.codigo_acesso if gerente else None,
                entradas_abertas=d.entradas_abertas if gerente else None,
            )
            for d in disciplinas
        ]

    async def _detalhe(self, tenant: Tenant, disciplina: Disciplina) -> DisciplinaDetalhe:
        linha = (await self._montar(tenant, [disciplina]))[0]
        professores = await self.repository.ids_professores(disciplina.id)
        gerente = pode_gerenciar(tenant, professores)
        alunos = await self.repository.contar_alunos_ativos([disciplina.id]) if gerente else {}
        return DisciplinaDetalhe(
            **linha.model_dump(exclude={"professores"}),
            professores=await self._professores(disciplina.id, com_email=gerente),
            total_alunos=alunos.get(disciplina.id, 0) if gerente else None,
            materiais_prontos=await self._materiais().contar_prontos(disciplina.id) if gerente else None,
        )

    async def _tutor_out(self, tutor: Tutor) -> TutorOut:
        liberado = await self.tutor_liberado(tutor.disciplina_id)
        return TutorOut(
            disciplina_id=tutor.disciplina_id,
            nome=tutor.nome,
            instrucoes=tutor.instrucoes,
            nivel_ajuda=tutor.nivel_ajuda,
            nao_resolver_provas=tutor.nao_resolver_provas,
            atualizado_em=tutor.atualizado_em,
            liberado=liberado,
            aviso=None if liberado else AVISO_TUTOR_SEM_MATERIAL,
        )


def _nome_padrao_tutor(disciplina: Disciplina) -> str:
    return f"Tutor de {disciplina.nome}"


def _acesso_out(disciplina: Disciplina) -> AcessoOut:
    return AcessoOut(
        codigo_acesso=disciplina.codigo_acesso,
        entradas_abertas=disciplina.entradas_abertas,
        senha_definida=disciplina.senha_acesso_hash is not None,
        senha_minimo=get_limits().senha_disciplina_caracteres,
    )


def _conflito_de_disciplina(exc: IntegrityError) -> ConflictError:
    restricao = getattr(getattr(exc.orig, "diag", None), "constraint_name", "") or ""
    if "codigo_acesso" in restricao:
        return ConflictError("O código gerado acabou de ser usado. Tente de novo.", code="CODIGO_EM_USO")
    return ConflictError(
        "Já existe uma disciplina com este código acadêmico e período nesta escola.",
        code="DISCIPLINA_DUPLICADA",
    )
