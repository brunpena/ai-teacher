import logging
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import Row
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_limits
from app.core.email import Email, agendar_email, link_da_escola
from app.core.exceptions import AppError, ConflictError, ForbiddenError, GoneError, NotFoundError
from app.core.security import gerar_token_opaco, hash_token
from app.core.validadores import normalizar_email
from app.database import definir_escola_ativa
from app.modules.escolas.models import Convite, Escola, EscolaMembro
from app.modules.escolas.policies import (
    convite_pendente,
    motivo_para_nao_desativar,
    slug_reservado,
    status_do_convite,
    vinculo_permite_entrar,
)
from app.modules.escolas.repository import EscolaRepository

logger = logging.getLogger(__name__)

# Complemento de "Você recebeu um convite para ..."
_CONVITE_PARA = {
    "admin": "administrar a escola",
    "professor": "dar aula na escola",
    "aluno": "estudar na escola",
}


class EscolaService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = EscolaRepository(db)

    async def obter_por_slug(self, slug: str) -> Escola | None:
        return await self.repository.obter_por_slug(slug)

    async def obter(self, escola_id: uuid.UUID) -> Escola | None:
        return await self.repository.obter(escola_id)

    async def papel_ativo(self, escola: Escola, usuario_id: uuid.UUID) -> str | None:
        """Papel do usuário na escola, ou None se ele não for membro ativo.

        Usado no login e no refresh, antes de existir um tenant: prende a sessão
        à escola (RLS) para conseguir ler o vínculo em `escola_membros`.
        """
        await definir_escola_ativa(self.db, escola.id, usuario_id)
        vinculo = await self.repository.obter_vinculo(escola.id, usuario_id)
        return vinculo.papel if vinculo_permite_entrar(vinculo) else None

    async def obter_vinculo(self, escola_id: uuid.UUID, usuario_id: uuid.UUID) -> EscolaMembro | None:
        """Vínculo do usuário na escola ativa da sessão (ativo ou não). Usado pelas disciplinas (RF-14)."""
        return await self.repository.obter_vinculo(escola_id, usuario_id)

    async def vincular_aluno(self, escola_id: uuid.UUID, usuario_id: uuid.UUID) -> None:
        """Vínculo de aluno criado ao entrar numa disciplina com código e senha (UC-24). Sem commit.

        RN-14: um papel por escola, então quem já é admin ou professor aqui não vira
        aluno. Membro desativado pelo admin (RF-16) não volta sozinho pelo código.
        """
        vinculo = await self.repository.obter_vinculo(escola_id, usuario_id)
        if vinculo is None:
            await self.repository.adicionar(
                EscolaMembro(escola_id=escola_id, usuario_id=usuario_id, papel="aluno")
            )
            return
        if vinculo.papel != "aluno":
            raise ConflictError(
                "Sua conta já participa desta escola com outro papel. Uma conta tem um só papel"
                " em cada escola: use outro e-mail para entrar como aluno.",
                code="PAPEL_DIFERENTE_NA_ESCOLA",
            )
        if not vinculo.ativo:
            raise ForbiddenError(
                "Seu acesso a esta escola foi desativado. Fale com a escola.", code="MEMBRO_DESATIVADO"
            )

    # ---------- Superadmin (sessão de get_admin_db) ----------

    async def listar_com_resumo(self) -> list[Row]:
        return await self.repository.listar_com_resumo(datetime.now(UTC))

    async def cadastrar(
        self, nome: str, slug: str, email_admin: str, criado_por: uuid.UUID
    ) -> tuple[Escola, Convite, bool]:
        """UC-06 / RF-10: cria a escola e convida o primeiro admin, numa transação só.

        Devolve a escola, o convite e se o e-mail do convite entrou na fila.
        """
        if slug_reservado(slug):
            raise ConflictError("Este subdomínio é reservado. Escolha outro.", code="SLUG_RESERVADO")
        if await self.repository.obter_por_slug(slug):
            raise ConflictError("Já existe uma escola com este subdomínio.", code="SLUG_EM_USO")

        escola = Escola(nome=nome, slug=slug, limite_msgs_aluno_dia=get_limits().msgs_por_aluno_dia)
        try:
            await self.repository.adicionar(escola)
        except IntegrityError as exc:  # outra requisição criou o mesmo slug no meio do caminho
            await self.repository.rollback()
            raise ConflictError("Já existe uma escola com este subdomínio.", code="SLUG_EM_USO") from exc

        convite, token = await self._novo_convite(escola, email_admin, "admin", criado_por)
        await self.repository.commit()
        enviado = await self._enviar_convite(escola, convite, token)
        return escola, convite, enviado

    # ---------- Convites do admin (sessão sob RLS, presa à escola do admin) ----------

    async def listar_convites(self, status: str | None) -> list[tuple[Convite, str]]:
        """Convites da escola ativa, do mais novo ao mais antigo, com a situação de cada um."""
        agora = datetime.now(UTC)
        convites = await self.repository.listar_convites(status, agora)
        return [(convite, status_do_convite(convite, agora)) for convite in convites]

    async def resumo(self, escola_id: uuid.UUID) -> tuple[dict[str, int], int]:
        """Membros ativos por papel e convites pendentes: só contagens, sem dados pessoais."""
        membros = await self.repository.contar_membros_ativos(escola_id)
        pendentes = await self.repository.contar_convites_pendentes(datetime.now(UTC))
        return membros, pendentes

    async def convidar(
        self, escola_id: uuid.UUID, emails: list[str], papel: str, criado_por: uuid.UUID
    ) -> tuple[list[tuple[Convite, bool]], list[tuple[str, str]]]:
        """UC-08 / RF-11: convida um ou vários e-mails com o mesmo papel.

        Cada e-mail recusado volta com o motivo, sem impedir os outros. Quem já é
        membro ativo não recebe convite (RN-14). Convite vencido para o mesmo
        e-mail é renovado (RF-12); convite ainda pendente fica como está.
        Devolve os convites com o resultado da fila e os e-mails recusados.
        """
        limite = get_limits().max_convites_por_envio
        if len(emails) > limite:
            raise AppError(f"Envie no máximo {limite} e-mails de cada vez.", code="MUITOS_EMAILS")

        validos: list[str] = []
        recusados: list[tuple[str, str]] = []
        for email in emails:
            try:
                validos.append(normalizar_email(email))
            except ValueError:
                recusados.append((email, "email_invalido"))

        escola = await self.repository.obter(escola_id)
        if escola is None:
            raise NotFoundError("Escola não encontrada.", code="ESCOLA_NAO_ENCONTRADA")
        membros = await self.repository.emails_de_membros_ativos(escola_id, validos) if validos else set()
        em_aberto = await self.repository.convites_em_aberto(validos) if validos else {}

        agora = datetime.now(UTC)
        prontos: list[tuple[Convite, str]] = []
        try:
            for email in validos:
                existente = em_aberto.get(email)
                if email in membros:
                    recusados.append((email, "ja_e_membro"))
                elif existente is not None and convite_pendente(existente, agora):
                    recusados.append((email, "convite_pendente"))
                elif existente is not None:
                    existente.papel = papel
                    existente.criado_por = criado_por
                    prontos.append((existente, self._renovar_token(existente)))
                else:
                    prontos.append(await self._novo_convite(escola, email, papel, criado_por))
            await self.repository.commit()
        except IntegrityError as exc:  # outro envio criou um convite para o mesmo e-mail agora há pouco
            await self.repository.rollback()
            raise ConflictError(
                "Outro envio para estes e-mails aconteceu agora há pouco. Confira a lista e tente de novo.",
                code="CONVITE_EM_ANDAMENTO",
            ) from exc

        convidados = [
            (convite, await self._enviar_convite(escola, convite, token)) for convite, token in prontos
        ]
        return convidados, recusados

    async def reenviar_convite(self, escola_id: uuid.UUID, convite_id: uuid.UUID) -> tuple[Convite, bool]:
        """RF-12: gera um link novo com prazo novo. O link anterior para de funcionar."""
        convite = await self.repository.obter_convite(convite_id)
        if convite is None:
            raise NotFoundError("Convite não encontrado.", code="CONVITE_NAO_ENCONTRADO")
        if convite.aceito_em is not None:
            raise ConflictError("Este convite já foi aceito.", code="CONVITE_JA_ACEITO")
        if await self.repository.emails_de_membros_ativos(escola_id, [convite.email]):
            raise ConflictError("Esta pessoa já faz parte da escola.", code="JA_E_MEMBRO")

        escola = await self.repository.obter(escola_id)
        if escola is None:
            raise NotFoundError("Escola não encontrada.", code="ESCOLA_NAO_ENCONTRADA")
        token = self._renovar_token(convite)
        await self.repository.commit()
        return convite, await self._enviar_convite(escola, convite, token)

    # ---------- Membros do admin (UC-08, RF-16) ----------

    async def listar_membros(self, escola_id: uuid.UUID, papel: str | None, ativo: bool | None) -> list[Row]:
        return await self.repository.listar_membros(escola_id, papel, ativo)

    async def desativar_membro(
        self, escola_id: uuid.UUID, usuario_id: uuid.UUID, ator_id: uuid.UUID
    ) -> Row:
        """RF-16: tira o acesso sem apagar o histórico (conversas, matrículas).

        Desativar quem já está inativo não muda nada. As sessões do usuário nesta
        escola são revogadas; o login e o refresh também recusam membro inativo.
        """
        membro = await self._membro_ou_404(escola_id, usuario_id)
        admins = await self.repository.contar_admins_ativos_travados(escola_id)
        motivo = motivo_para_nao_desativar(usuario_id, ator_id, membro.papel, membro.ativo, admins)
        if motivo == "NAO_PODE_DESATIVAR_A_SI_MESMO":
            raise ConflictError("Você não pode desativar a si mesmo.", code=motivo)
        if motivo == "ULTIMO_ADMIN":
            raise ConflictError("A escola precisa ter ao menos um admin ativo.", code=motivo)
        if membro.ativo:
            membro.ativo = False
            await self.repository.revogar_sessoes_da_escola(usuario_id, escola_id, datetime.now(UTC))
        await self.repository.commit()
        return await self._membro_na_lista(escola_id, usuario_id)

    async def reativar_membro(self, escola_id: uuid.UUID, usuario_id: uuid.UUID) -> Row:
        """RF-16: devolve o acesso com o mesmo papel. Reativar quem já está ativo não muda nada."""
        membro = await self._membro_ou_404(escola_id, usuario_id)
        if not membro.ativo:
            membro.ativo = True
        await self.repository.commit()
        return await self._membro_na_lista(escola_id, usuario_id)

    async def _membro_ou_404(self, escola_id: uuid.UUID, usuario_id: uuid.UUID) -> EscolaMembro:
        membro = await self.repository.obter_membro_travado(escola_id, usuario_id)
        if membro is None:  # de outra escola, o RLS e o filtro por escola escondem
            raise NotFoundError("Membro não encontrado.", code="MEMBRO_NAO_ENCONTRADO")
        return membro

    async def _membro_na_lista(self, escola_id: uuid.UUID, usuario_id: uuid.UUID) -> Row:
        for linha in await self.repository.listar_membros(escola_id, None, None):
            if linha.usuario_id == usuario_id:
                return linha
        raise NotFoundError("Membro não encontrado.", code="MEMBRO_NAO_ENCONTRADO")

    # ---------- Aceite (UC-01) ----------

    async def convite_para_aceitar(self, escola: Escola, token: str) -> Convite:
        """Convite pendente desta escola com este token (UC-01, RN-09).

        Prende a sessão à escola do subdomínio antes de buscar: o RLS esconde
        convites de outras escolas, então um link de outra escola dá "não encontrado".
        """
        await definir_escola_ativa(self.db, escola.id)
        convite = await self.repository.obter_convite_por_hash(hash_token(token))
        if convite is None:
            raise NotFoundError(
                "Convite não encontrado. Confira o link ou peça um novo convite à escola.",
                code="CONVITE_INVALIDO",
            )
        if convite.aceito_em is not None:
            raise ConflictError(
                "Este convite já foi usado. Entre com seu e-mail e senha.", code="CONVITE_JA_ACEITO"
            )
        if not convite_pendente(convite, datetime.now(UTC)):
            raise GoneError("Este convite venceu. Peça um novo à sua escola.", code="CONVITE_EXPIRADO")
        return convite

    async def registrar_aceite(self, convite: Convite, usuario_id: uuid.UUID, agora: datetime) -> None:
        """Cria o vínculo com o papel do convite e marca o convite como usado. Não faz commit.

        RN-14: um papel por escola. Quem já é membro ativo não usa convite; membro
        desativado (RF-16) que recebe convite novo volta, com o papel do convite.
        """
        vinculo = await self.repository.obter_vinculo(convite.escola_id, usuario_id)
        if vinculo is not None and vinculo.ativo:
            raise ConflictError(
                "Você já faz parte desta escola. Entre com seu e-mail e senha.", code="JA_E_MEMBRO"
            )
        if vinculo is not None:
            vinculo.ativo = True
            vinculo.papel = convite.papel
        else:
            await self.repository.adicionar(
                EscolaMembro(escola_id=convite.escola_id, usuario_id=usuario_id, papel=convite.papel)
            )
        convite.aceito_em = agora

    async def _novo_convite(
        self, escola: Escola, email: str, papel: str, criado_por: uuid.UUID
    ) -> tuple[Convite, str]:
        """Grava o convite com o hash do token (RN-09) e devolve o token, que só vai no e-mail."""
        token, token_hash = gerar_token_opaco()
        convite = Convite(
            escola_id=escola.id,
            email=email,
            papel=papel,
            token_hash=token_hash,
            criado_por=criado_por,
            expira_em=datetime.now(UTC) + timedelta(days=get_limits().validade_convite_dias),
        )
        await self.repository.adicionar(convite)
        return convite, token

    @staticmethod
    def _renovar_token(convite: Convite) -> str:
        """Troca o token e reabre o prazo. Só o hash fica no banco, então o link antigo morre."""
        token, token_hash = gerar_token_opaco()
        convite.token_hash = token_hash
        convite.expira_em = datetime.now(UTC) + timedelta(days=get_limits().validade_convite_dias)
        return token

    async def _enviar_convite(self, escola: Escola, convite: Convite, token: str) -> bool:
        """Enfileira o e-mail. Se a fila falhar, o convite continua salvo e pode ser reenviado (RF-12)."""
        dias = get_limits().validade_convite_dias
        texto = (
            "Olá!\n\n"
            f"Você recebeu um convite para {_CONVITE_PARA[convite.papel]} {escola.nome} no aivo.\n\n"
            f"Para criar sua conta, abra o link abaixo. Ele vale por {dias} dias"
            f" e só funciona com este e-mail ({convite.email}).\n\n"
            f"{link_da_escola(escola.slug, f'/convite/{token}')}\n\n"
            "Se você não esperava este convite, pode ignorar esta mensagem.\n"
        )
        try:
            await agendar_email(
                Email(para=convite.email, assunto=f"Convite para {escola.nome} no aivo", texto=texto)
            )
        except Exception:
            logger.exception("Falha ao enfileirar o e-mail do convite %s", convite.id)
            return False
        return True
