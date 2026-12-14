"""Login, refresh, logout, sessão atual, aceite de convite, recuperação de senha e verificação de e-mail.

UC-01, UC-02, UC-03, UC-05, UC-24, RF-01, RF-02, RF-03, RF-04, RF-05, RF-44, RNF-01, RNF-03,
RNF-04, RNF-05, RN-14, RN-16.
"""

import asyncio
import ipaddress
import logging
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import lru_cache

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_limits, get_settings
from app.core.email import Email, agendar_email, link_da_escola
from app.core.exceptions import (
    AppError,
    ConflictError,
    ForbiddenError,
    GoneError,
    NotFoundError,
    TooManyRequestsError,
    UnauthorizedError,
)
from app.core.rate_limit import limpar_falhas, registrar_falha, tentativas_esgotadas
from app.core.security import (
    AccessClaims,
    criar_access_token,
    gerar_token_opaco,
    hash_senha,
    hash_token,
    senha_precisa_rehash,
    verificar_senha,
)
from app.database import definir_escola_ativa
from app.database.session import get_admin_sessionmaker
from app.modules.auth.models import Sessao, TokenEmail, Usuario
from app.modules.auth.policies import credenciais_validas, pode_entrar_sem_escola, pode_excluir_a_propria_conta
from app.modules.auth.repository import AuthRepository
from app.modules.auth.schemas import (
    AceitarConvite,
    CadastroPorCodigo,
    ConviteInfo,
    EntradaPorCodigo,
    RedefinirSenha,
    SessaoOut,
    TokensComDisciplina,
    TokensOut,
    UsuarioOut,
)
from app.modules.disciplinas.service import DisciplinaService
from app.modules.escolas.models import Escola
from app.modules.escolas.schemas import EscolaResumo
from app.modules.escolas.service import EscolaService

logger = logging.getLogger(__name__)

ESCOPO_LOGIN = "login"
ESCOPO_EMAIL_CONTA = "email-conta"  # pedidos de recuperação de senha e de reenvio da verificação
MSG_CREDENCIAIS = "E-mail ou senha incorretos."
MSG_ESQUECI_SENHA = (
    "Se houver uma conta com este e-mail, enviamos um link para criar uma nova senha."
    " Confira sua caixa de entrada e o spam."
)

RECUPERACAO = "recuperacao"
VERIFICACAO = "verificacao"

# Mensagens de link inválido, já usado e vencido, por tipo de token
_ERROS_TOKEN = {
    RECUPERACAO: (
        "Link de redefinição inválido. Peça um novo em \"Esqueci minha senha\".",
        "Este link já foi usado ou foi trocado por um mais novo. Peça um novo se precisar.",
        "Este link venceu. Peça um novo em \"Esqueci minha senha\".",
    ),
    VERIFICACAO: (
        "Link de verificação inválido. Peça um novo depois de entrar.",
        "Este link já foi usado ou foi trocado por um mais novo.",
        "Este link venceu. Entre e peça um novo e-mail de verificação.",
    ),
}


@dataclass(frozen=True)
class Origem:
    """De onde vem a requisição: escola do subdomínio, IP real e navegador."""

    escola_slug: str | None
    ip: str | None
    user_agent: str | None


@lru_cache
def _hash_ficticio() -> str:
    # Conta inexistente também passa pelo Argon2: o tempo de resposta não revela se o e-mail existe
    return hash_senha("senha-ficticia-para-igualar-o-tempo")


def _ip_valido(ip: str | None) -> str | None:
    try:
        return str(ipaddress.ip_address(ip)) if ip else None
    except ValueError:
        return None


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = AuthRepository(db)
        self.escolas = EscolaService(db)

    # ---------- Login (UC-02) ----------

    async def login(self, email: str, senha: str, origem: Origem) -> TokensOut:
        limits = get_limits()
        chave = (email, origem.ip or "sem-ip")
        if await tentativas_esgotadas(ESCOPO_LOGIN, chave, limits.tentativas_login_por_minuto):
            raise TooManyRequestsError(
                "Muitas tentativas de login. Aguarde um minuto e tente de novo.",
                code="LOGIN_BLOQUEADO",
            )

        escola = await self._escola_do_subdominio(origem.escola_slug)

        usuario = await self.repository.obter_usuario_por_email(email)
        senha_hash = usuario.senha_hash if usuario else _hash_ficticio()
        senha_confere = await asyncio.to_thread(verificar_senha, senha, senha_hash)

        papel: str | None = None
        entrou = credenciais_validas(usuario, senha_confere)
        if entrou and escola is not None:
            papel = await self.escolas.papel_ativo(escola, usuario.id)
            entrou = papel is not None
        elif entrou:
            entrou = pode_entrar_sem_escola(usuario)

        if not entrou:
            await registrar_falha(ESCOPO_LOGIN, chave, limits.janela_tentativas_segundos)
            raise UnauthorizedError(MSG_CREDENCIAIS, code="CREDENCIAIS_INVALIDAS")

        await limpar_falhas(ESCOPO_LOGIN, chave)
        if escola is not None and not escola.ativa:
            raise ForbiddenError(
                "O acesso a esta escola está temporariamente indisponível.", code="ESCOLA_SUSPENSA"
            )

        if senha_precisa_rehash(usuario.senha_hash):
            usuario.senha_hash = await asyncio.to_thread(hash_senha, senha)

        return await self._abrir_sessao(usuario, escola, papel, origem)

    # ---------- Refresh com rotação (RF-03) ----------

    async def renovar(self, refresh_token: str, origem: Origem) -> TokensOut:
        limits = get_limits()
        agora = datetime.now(UTC)
        sessao = await self.repository.obter_sessao_por_hash(hash_token(refresh_token))
        if sessao is None:
            raise UnauthorizedError("Sessão inválida. Entre novamente.", code="SESSAO_INVALIDA")

        if sessao.revogada_em is not None:
            tolerancia = timedelta(seconds=limits.refresh_reuso_tolerancia_segundos)
            if agora - sessao.revogada_em <= tolerancia:
                # Outra aba renovou primeiro: o front não deve apagar os cookies novos
                raise UnauthorizedError("Sessão já renovada.", code="SESSAO_JA_RENOVADA")
            # Token antigo reaparecendo: pode ter sido roubado. Derruba todas as sessões.
            await self.repository.revogar_sessoes_do_usuario(sessao.usuario_id, agora)
            await self.repository.commit()
            raise UnauthorizedError("Sessão inválida. Entre novamente.", code="SESSAO_INVALIDA")

        if sessao.expira_em <= agora:
            raise UnauthorizedError("Sessão expirada. Entre novamente.", code="SESSAO_EXPIRADA")

        escola = await self.escolas.obter(sessao.escola_id) if sessao.escola_id else None
        slug_da_sessao = escola.slug if escola else None
        if slug_da_sessao != (origem.escola_slug.lower() if origem.escola_slug else None):
            raise UnauthorizedError("Sua sessão não pertence a esta escola.", code="ESCOLA_DIFERENTE")

        usuario = await self.repository.obter_usuario(sessao.usuario_id)
        papel = None
        if usuario is not None and usuario.ativo and escola is not None:
            if not escola.ativa:
                raise ForbiddenError(
                    "O acesso a esta escola está temporariamente indisponível.", code="ESCOLA_SUSPENSA"
                )
            papel = await self.escolas.papel_ativo(escola, usuario.id)
            ainda_pode = papel is not None
        else:
            ainda_pode = usuario is not None and usuario.ativo and pode_entrar_sem_escola(usuario)

        sessao.revogada_em = agora
        if not ainda_pode:
            # Desativado da escola ou da plataforma depois do login (RF-16)
            await self.repository.commit()
            raise UnauthorizedError("Seu acesso foi encerrado.", code="ACESSO_ENCERRADO")

        return await self._abrir_sessao(usuario, escola, papel, origem)

    # ---------- Logout (UC-05) ----------

    async def sair(self, refresh_token: str) -> None:
        sessao = await self.repository.obter_sessao_por_hash(hash_token(refresh_token))
        if sessao is not None and sessao.revogada_em is None:
            sessao.revogada_em = datetime.now(UTC)
            await self.repository.commit()

    # ---------- Aceitar convite (UC-01) ----------

    async def ver_convite(self, token: str, origem: Origem) -> ConviteInfo:
        escola = await self._escola_para_convite(origem.escola_slug)
        convite = await self.escolas.convite_para_aceitar(escola, token)
        conta = await self.repository.obter_usuario_por_email(convite.email)
        return ConviteInfo(
            escola=EscolaResumo.model_validate(escola),
            email=convite.email,
            papel=convite.papel,
            expira_em=convite.expira_em,
            conta_existente=conta is not None,
        )

    async def aceitar_convite(self, dados: AceitarConvite, origem: Origem) -> TokensOut:
        """Cria a conta (ou confirma a existente pela senha), entra na escola e já abre a sessão.

        A conta é sempre a do e-mail do convite (RN-09). Abrir o link recebido no
        e-mail confirma o endereço, então o e-mail já fica verificado (RF-05).
        """
        escola = await self._escola_para_convite(origem.escola_slug)
        convite = await self.escolas.convite_para_aceitar(escola, dados.token)
        agora = datetime.now(UTC)

        usuario = await self.repository.obter_usuario_por_email(convite.email)
        if usuario is None:
            usuario = await self._criar_conta(
                convite.email, dados.nome, dados.senha, dados.aceite_termos, agora, email_verificado=True
            )
        else:
            await self._confirmar_conta(usuario, dados, origem)

        if usuario.email_verificado_em is None:
            usuario.email_verificado_em = agora
        await self.escolas.registrar_aceite(convite, usuario.id, agora)
        return await self._abrir_sessao(usuario, escola, convite.papel, origem)

    async def _criar_conta(
        self,
        email: str,
        nome: str | None,
        senha: str,
        aceite_termos: bool,
        agora: datetime,
        email_verificado: bool,
    ) -> Usuario:
        """Conta nova (RF-01). Pelo convite o e-mail já fica verificado; pelo código, não (RF-05)."""
        minimo = get_limits().senha_min_caracteres
        if not nome or len(nome) < 2:
            raise AppError("Informe seu nome.", code="NOME_OBRIGATORIO")
        if len(senha) < minimo:
            raise AppError(f"A senha precisa ter pelo menos {minimo} caracteres.", code="SENHA_CURTA")
        if not aceite_termos:
            raise AppError("Para criar a conta, aceite o termo de uso.", code="TERMOS_NAO_ACEITOS")

        senha_hash = await asyncio.to_thread(hash_senha, senha)
        try:
            return await self.repository.adicionar_usuario(
                Usuario(
                    email=email,
                    nome=nome,
                    senha_hash=senha_hash,
                    email_verificado_em=agora if email_verificado else None,
                    termos_aceitos_em=agora,
                )
            )
        except IntegrityError as exc:  # a mesma conta foi criada por outro convite no mesmo instante
            raise ConflictError(
                "Esta conta acabou de ser criada. Tente de novo.", code="CONTA_JA_EXISTE"
            ) from exc

    async def _confirmar_conta(self, usuario: Usuario, dados: AceitarConvite, origem: Origem) -> None:
        """Conta existente: a senha atual prova que é o dono. Erros contam no mesmo limite do login."""
        limits = get_limits()
        chave = (usuario.email, origem.ip or "sem-ip")
        if await tentativas_esgotadas(ESCOPO_LOGIN, chave, limits.tentativas_login_por_minuto):
            raise TooManyRequestsError(
                "Muitas tentativas. Aguarde um minuto e tente de novo.", code="LOGIN_BLOQUEADO"
            )
        if not usuario.ativo:
            raise ForbiddenError("Sua conta está desativada.", code="CONTA_DESATIVADA")
        if not await asyncio.to_thread(verificar_senha, dados.senha, usuario.senha_hash):
            await registrar_falha(ESCOPO_LOGIN, chave, limits.janela_tentativas_segundos)
            raise UnauthorizedError("Senha incorreta.", code="CREDENCIAIS_INVALIDAS")
        await limpar_falhas(ESCOPO_LOGIN, chave)

        if usuario.termos_aceitos_em is None:
            if not dados.aceite_termos:
                raise AppError("Para continuar, aceite o termo de uso.", code="TERMOS_NAO_ACEITOS")
            usuario.termos_aceitos_em = datetime.now(UTC)

    # ---------- Entrar na disciplina com código e senha (UC-24, RF-01, RF-44) ----------

    async def cadastrar_por_codigo(self, dados: CadastroPorCodigo, origem: Origem) -> TokensComDisciplina:
        """Visitante sem conta: confere código e senha da disciplina, cria a conta de aluno,
        o vínculo com a escola e a matrícula, e já abre a sessão.

        O código é conferido antes de olhar o e-mail: sem código válido a rota não
        revela se o e-mail tem conta. E-mail com conta pede para entrar com a senha
        (`/auth/disciplina/entrar`). Tudo numa transação: se a matrícula for recusada
        (entradas fechadas, disciplina arquivada), a conta não é criada.
        """
        escola = await self._escola_para_convite(origem.escola_slug)
        await definir_escola_ativa(self.db, escola.id)
        disciplinas = DisciplinaService(self.db)
        disciplina = await disciplinas.conferir_codigo(
            dados.codigo, dados.senha_disciplina, (dados.email, origem.ip or "sem-ip")
        )
        if await self.repository.obter_usuario_por_email(dados.email) is not None:
            raise ConflictError(
                "Já existe uma conta com este e-mail. Entre com a senha da sua conta para usar o código.",
                code="CONTA_JA_EXISTE",
            )
        usuario = await self._criar_conta(
            dados.email, dados.nome, dados.senha, dados.aceite_termos, datetime.now(UTC), email_verificado=False
        )
        await self.escolas.vincular_aluno(escola.id, usuario.id)
        await disciplinas.matricular(disciplina, usuario.id)
        tokens = await self._abrir_sessao(usuario, escola, "aluno", origem)
        # A conta não chegou por um link de e-mail: precisa verificar o endereço (RF-05)
        await self.enviar_verificacao(usuario, escola)
        return TokensComDisciplina(**tokens.model_dump(), disciplina_id=disciplina.id)

    async def entrar_por_codigo(self, dados: EntradaPorCodigo, origem: Origem) -> TokensComDisciplina:
        """Quem já tem conta e ainda não é aluno desta escola (ex.: aluno de outra escola).

        A senha da conta prova o dono e conta no mesmo limite do login. Cria o vínculo
        de aluno (RN-14: quem tem outro papel aqui é recusado) e a matrícula.
        """
        escola = await self._escola_para_convite(origem.escola_slug)
        await definir_escola_ativa(self.db, escola.id)
        disciplinas = DisciplinaService(self.db)
        disciplina = await disciplinas.conferir_codigo(
            dados.codigo, dados.senha_disciplina, (dados.email, origem.ip or "sem-ip")
        )

        limits = get_limits()
        chave = (dados.email, origem.ip or "sem-ip")
        if await tentativas_esgotadas(ESCOPO_LOGIN, chave, limits.tentativas_login_por_minuto):
            raise TooManyRequestsError(
                "Muitas tentativas de login. Aguarde um minuto e tente de novo.", code="LOGIN_BLOQUEADO"
            )
        usuario = await self.repository.obter_usuario_por_email(dados.email)
        senha_hash = usuario.senha_hash if usuario else _hash_ficticio()
        senha_confere = await asyncio.to_thread(verificar_senha, dados.senha, senha_hash)
        if not credenciais_validas(usuario, senha_confere):
            await registrar_falha(ESCOPO_LOGIN, chave, limits.janela_tentativas_segundos)
            raise UnauthorizedError(MSG_CREDENCIAIS, code="CREDENCIAIS_INVALIDAS")
        await limpar_falhas(ESCOPO_LOGIN, chave)

        if usuario.termos_aceitos_em is None:
            if not dados.aceite_termos:
                raise AppError("Para continuar, aceite o termo de uso.", code="TERMOS_NAO_ACEITOS")
            usuario.termos_aceitos_em = datetime.now(UTC)

        await self.escolas.vincular_aluno(escola.id, usuario.id)
        await disciplinas.matricular(disciplina, usuario.id)
        tokens = await self._abrir_sessao(usuario, escola, "aluno", origem)
        return TokensComDisciplina(**tokens.model_dump(), disciplina_id=disciplina.id)

    async def _escola_para_convite(self, slug: str | None) -> Escola:
        """O convite sempre é aberto no subdomínio da escola que convidou."""
        if not slug:
            raise ForbiddenError("Escola não informada.", code="ESCOLA_NAO_INFORMADA")
        escola = await self._escola_do_subdominio(slug)
        if not escola.ativa:
            raise ForbiddenError(
                "O acesso a esta escola está temporariamente indisponível.", code="ESCOLA_SUSPENSA"
            )
        return escola

    # ---------- Recuperar senha (UC-03, RF-04) ----------

    async def esqueci_senha(self, email: str, origem: Origem) -> None:
        """Gera o link de redefinição e enfileira o e-mail. A resposta é sempre a mesma.

        Só envia para quem poderia entrar naquele endereço: membro ativo da escola
        do subdomínio ou, sem escola, o superadmin. Conta inexistente, desativada ou
        de fora da escola não recebe nada, e a rota não revela qual foi o caso.
        Todo pedido conta no limite (e-mail e IP), exista a conta ou não.
        """
        await self._conferir_pedidos_email(email, origem)
        escola = await self._escola_do_subdominio(origem.escola_slug)

        usuario = await self.repository.obter_usuario_por_email(email)
        if usuario is None or not usuario.ativo:
            return
        if escola is not None:
            if await self.escolas.papel_ativo(escola, usuario.id) is None:
                return
        elif not pode_entrar_sem_escola(usuario):
            return

        minutos = get_limits().validade_recuperacao_senha_minutos
        token = await self._novo_token_email(usuario, RECUPERACAO, timedelta(minutes=minutos))
        await self.repository.commit()
        texto = (
            f"Olá, {usuario.nome}!\n\n"
            "Recebemos um pedido para criar uma nova senha para a sua conta no aivo.\n\n"
            f"Para continuar, abra o link abaixo. Ele vale por {minutos} minutos"
            " e só pode ser usado uma vez. Ao trocar a senha, todas as sessões abertas serão encerradas.\n\n"
            f"{self._link(escola, f'/redefinir-senha/{token}')}\n\n"
            "Se você não pediu, ignore esta mensagem: sua senha continua a mesma.\n"
        )
        await self._enfileirar(Email(para=usuario.email, assunto="Redefinir sua senha no aivo", texto=texto))

    async def redefinir_senha(self, dados: RedefinirSenha) -> None:
        """Troca a senha pelo link do e-mail e encerra todas as sessões abertas do usuário.

        O link chegou no e-mail, então o endereço também fica verificado (RF-05).
        """
        token = await self._token_valido(dados.token, RECUPERACAO)
        minimo = get_limits().senha_min_caracteres
        if len(dados.senha) < minimo:
            raise AppError(f"A senha precisa ter pelo menos {minimo} caracteres.", code="SENHA_CURTA")

        usuario = await self.repository.obter_usuario(token.usuario_id)
        if usuario is None or not usuario.ativo:
            raise ForbiddenError("Sua conta está desativada.", code="CONTA_DESATIVADA")

        agora = datetime.now(UTC)
        usuario.senha_hash = await asyncio.to_thread(hash_senha, dados.senha)
        usuario.atualizado_em = agora
        if usuario.email_verificado_em is None:
            usuario.email_verificado_em = agora
        token.usado_em = agora
        await self.repository.invalidar_tokens_email(usuario.id, (RECUPERACAO, VERIFICACAO), agora)
        await self.repository.revogar_sessoes_do_usuario(usuario.id, agora)
        await self.repository.commit()

    # ---------- Verificar e-mail (RF-05) ----------

    async def verificar_email(self, token_recebido: str) -> None:
        token = await self._token_valido(token_recebido, VERIFICACAO)
        usuario = await self.repository.obter_usuario(token.usuario_id)
        if usuario is None:
            raise NotFoundError(_ERROS_TOKEN[VERIFICACAO][0], code="TOKEN_INVALIDO")

        agora = datetime.now(UTC)
        if usuario.email_verificado_em is None:
            usuario.email_verificado_em = agora
        token.usado_em = agora
        await self.repository.invalidar_tokens_email(usuario.id, (VERIFICACAO,), agora)
        await self.repository.commit()

    async def reenviar_verificacao(self, claims: AccessClaims, origem: Origem) -> bool:
        """Novo link de verificação para o usuário logado. O link anterior para de funcionar."""
        usuario = await self.repository.obter_usuario(claims.usuario_id)
        if usuario is None or not usuario.ativo:
            raise UnauthorizedError("Faça login para continuar.", code="NAO_AUTENTICADO")
        if usuario.email_verificado_em is not None:
            raise ConflictError("Seu e-mail já está verificado.", code="EMAIL_JA_VERIFICADO")
        await self._conferir_pedidos_email(usuario.email, origem)
        escola = await self.escolas.obter(claims.escola_id) if claims.escola_id else None
        return await self.enviar_verificacao(usuario, escola)

    async def enviar_verificacao(self, usuario: Usuario, escola: Escola | None) -> bool:
        """Gera o token (invalidando os anteriores), faz commit e enfileira o e-mail.

        Também serve para a conta criada pelo código da disciplina (UC-24), que
        não chega por um link de e-mail e por isso precisa verificar o endereço.
        Devolve se o e-mail entrou na fila.
        """
        horas = get_limits().validade_verificacao_email_horas
        token = await self._novo_token_email(usuario, VERIFICACAO, timedelta(hours=horas))
        await self.repository.commit()
        texto = (
            f"Olá, {usuario.nome}!\n\n"
            "Confirme que este e-mail é seu para concluir o cadastro no aivo.\n\n"
            f"Abra o link abaixo. Ele vale por {horas} horas.\n\n"
            f"{self._link(escola, f'/verificar-email/{token}')}\n\n"
            "Se você não criou uma conta no aivo, pode ignorar esta mensagem.\n"
        )
        return await self._enfileirar(
            Email(para=usuario.email, assunto="Confirme seu e-mail no aivo", texto=texto)
        )

    async def _conferir_pedidos_email(self, email: str, origem: Origem) -> None:
        """Limite de pedidos de e-mail de conta por e-mail e IP. Todo pedido conta."""
        limits = get_limits()
        chave = (email, origem.ip or "sem-ip")
        if await tentativas_esgotadas(ESCOPO_EMAIL_CONTA, chave, limits.pedidos_email_conta):
            raise TooManyRequestsError(
                "Muitos pedidos para este e-mail. Aguarde um pouco e tente de novo.",
                code="PEDIDOS_EMAIL_BLOQUEADOS",
            )
        await registrar_falha(ESCOPO_EMAIL_CONTA, chave, limits.janela_pedidos_email_segundos)

    async def _novo_token_email(self, usuario: Usuario, tipo: str, validade: timedelta) -> str:
        """Grava só o hash e devolve o token, que vai no e-mail. Um token aberto por tipo. Sem commit."""
        agora = datetime.now(UTC)
        await self.repository.invalidar_tokens_email(usuario.id, (tipo,), agora)
        token, token_hash = gerar_token_opaco()
        await self.repository.adicionar_token_email(
            TokenEmail(usuario_id=usuario.id, tipo=tipo, token_hash=token_hash, expira_em=agora + validade)
        )
        return token

    async def _token_valido(self, token: str, tipo: str) -> TokenEmail:
        invalido, usado, vencido = _ERROS_TOKEN[tipo]
        registro = await self.repository.obter_token_email_por_hash(hash_token(token), tipo)
        if registro is None:
            raise NotFoundError(invalido, code="TOKEN_INVALIDO")
        if registro.usado_em is not None:
            raise ConflictError(usado, code="TOKEN_JA_USADO")
        if registro.expira_em <= datetime.now(UTC):
            raise GoneError(vencido, code="TOKEN_EXPIRADO")
        return registro

    @staticmethod
    def _link(escola: Escola | None, caminho: str) -> str:
        """Link no subdomínio da escola; sem escola (superadmin), no endereço base do front."""
        if escola is not None:
            return link_da_escola(escola.slug, caminho)
        return get_settings().frontend_url.rstrip("/") + caminho

    @staticmethod
    async def _enfileirar(email: Email) -> bool:
        """Falha na fila não derruba a rota: o token está salvo e dá para pedir de novo."""
        try:
            await agendar_email(email)
        except Exception:
            logger.exception("Falha ao enfileirar o e-mail de conta para %s", email.para)
            return False
        return True

    # ---------- Excluir a própria conta (RNF-05, LGPD) ----------

    async def excluir_conta(self, claims: AccessClaims, senha: str, origem: Origem) -> None:
        """Apaga as conversas e os vínculos do usuário em todas as escolas e anonimiza a conta.

        Atravessa escolas, por isso usa a sessão sem RLS (exceção à regra 4 do
        backend.md, só para esta operação). A senha atual confirma o pedido e os
        erros contam no mesmo limite do login. Superadmin e o único admin ativo de
        uma escola não podem se excluir. O e-mail de confirmação vai para o
        endereço original, depois do commit.
        """
        limits = get_limits()
        async with get_admin_sessionmaker()() as db_admin:
            repository = AuthRepository(db_admin)
            usuario = await repository.obter_usuario_travado(claims.usuario_id)
            if usuario is None or not usuario.ativo:
                raise UnauthorizedError("Faça login para continuar.", code="NAO_AUTENTICADO")

            chave = (usuario.email, origem.ip or "sem-ip")
            if await tentativas_esgotadas(ESCOPO_LOGIN, chave, limits.tentativas_login_por_minuto):
                raise TooManyRequestsError(
                    "Muitas tentativas. Aguarde um minuto e tente de novo.", code="LOGIN_BLOQUEADO"
                )
            if not await asyncio.to_thread(verificar_senha, senha, usuario.senha_hash):
                await registrar_falha(ESCOPO_LOGIN, chave, limits.janela_tentativas_segundos)
                raise ForbiddenError("Senha incorreta.", code="SENHA_INCORRETA")
            await limpar_falhas(ESCOPO_LOGIN, chave)

            if not pode_excluir_a_propria_conta(usuario):
                raise ForbiddenError(
                    "A conta de superadmin não pode ser excluída por aqui.", code="SUPERADMIN_NAO_PODE_EXCLUIR"
                )
            if await repository.escolas_sem_outro_admin(usuario.id):
                raise ConflictError(
                    "Você é o único admin ativo de uma escola. Passe a administração para outra pessoa"
                    " antes de excluir a conta.",
                    code="ULTIMO_ADMIN",
                )

            nome, email = usuario.nome, usuario.email
            apagadas = await repository.apagar_dados_do_usuario(usuario.id, email)
            await self._anonimizar(usuario)
            await repository.commit()

        logger.info("Conta %s excluída a pedido do usuário (RNF-05): %s", claims.usuario_id, apagadas)
        texto = (
            f"Olá, {nome}!\n\n"
            "Sua conta no aivo foi excluída, como você pediu. Apagamos suas conversas com o tutor,"
            " suas matrículas e seus vínculos com as escolas, e encerramos todas as sessões.\n\n"
            "Se você não pediu a exclusão, responda a este e-mail.\n"
        )
        await self._enfileirar(Email(para=email, assunto="Sua conta no aivo foi excluída", texto=texto))

    @staticmethod
    async def _anonimizar(usuario: Usuario) -> None:
        """A linha fica (disciplinas, convites e materiais criados pela pessoa apontam para ela),
        mas sem nome, e-mail nem senha que sirvam para alguma coisa."""
        senha_aleatoria, _ = gerar_token_opaco()
        usuario.nome = "Conta excluída"
        usuario.email = f"excluido-{usuario.id}@invalido"
        usuario.senha_hash = await asyncio.to_thread(hash_senha, senha_aleatoria)
        usuario.ativo = False
        usuario.is_superadmin = False
        usuario.email_verificado_em = None
        usuario.termos_aceitos_em = None
        usuario.atualizado_em = datetime.now(UTC)

    # ---------- Sessão atual (RF-06) ----------

    async def sessao_atual(self, claims: AccessClaims) -> SessaoOut:
        usuario = await self.repository.obter_usuario(claims.usuario_id)
        if usuario is None or not usuario.ativo:
            raise UnauthorizedError("Faça login para continuar.", code="NAO_AUTENTICADO")
        escola = await self.escolas.obter(claims.escola_id) if claims.escola_id else None
        return self._sessao_out(usuario, escola, claims.papel)

    # ---------- Internos ----------

    async def _escola_do_subdominio(self, slug: str | None) -> Escola | None:
        if not slug:
            return None
        escola = await self.escolas.obter_por_slug(slug)
        if escola is None:
            raise NotFoundError("Escola não encontrada.", code="ESCOLA_NAO_ENCONTRADA")
        return escola

    async def _abrir_sessao(
        self, usuario: Usuario, escola: Escola | None, papel: str | None, origem: Origem
    ) -> TokensOut:
        limits = get_limits()
        agora = datetime.now(UTC)
        refresh_token, refresh_hash = gerar_token_opaco()
        sessao = await self.repository.adicionar_sessao(
            Sessao(
                usuario_id=usuario.id,
                escola_id=escola.id if escola else None,
                token_hash=refresh_hash,
                expira_em=agora + timedelta(days=limits.refresh_token_expire_days),
                user_agent=(origem.user_agent or "")[:300] or None,
                ip=_ip_valido(origem.ip),
            )
        )
        await self.repository.commit()

        access_token = criar_access_token(
            usuario.id, escola.id if escola else None, papel, usuario.is_superadmin
        )
        return TokensOut(
            access_token=access_token,
            refresh_token=refresh_token,
            access_expira_em=agora + timedelta(minutes=limits.access_token_expire_minutes),
            refresh_expira_em=sessao.expira_em,
            sessao=self._sessao_out(usuario, escola, papel),
        )

    @staticmethod
    def _sessao_out(usuario: Usuario, escola: Escola | None, papel: str | None) -> SessaoOut:
        return SessaoOut(
            usuario=UsuarioOut(
                id=usuario.id,
                nome=usuario.nome,
                email=usuario.email,
                email_verificado=usuario.email_verificado_em is not None,
            ),
            escola=EscolaResumo.model_validate(escola) if escola else None,
            papel=papel,
            is_superadmin=usuario.is_superadmin,
        )
