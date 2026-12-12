"""Login, refresh, logout, sessão atual e aceite de convite.

UC-01, UC-02, UC-05, RF-01, RF-02, RF-03, RF-05, RNF-01, RNF-03, RNF-04.
"""

import asyncio
import ipaddress
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import lru_cache

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_limits
from app.core.exceptions import (
    AppError,
    ConflictError,
    ForbiddenError,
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
from app.modules.auth.models import Sessao, Usuario
from app.modules.auth.policies import credenciais_validas, pode_entrar_sem_escola
from app.modules.auth.repository import AuthRepository
from app.modules.auth.schemas import AceitarConvite, ConviteInfo, SessaoOut, TokensOut, UsuarioOut
from app.modules.escolas.models import Escola
from app.modules.escolas.schemas import EscolaResumo
from app.modules.escolas.service import EscolaService

ESCOPO_LOGIN = "login"
MSG_CREDENCIAIS = "E-mail ou senha incorretos."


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
            usuario = await self._criar_conta(convite.email, dados, agora)
        else:
            await self._confirmar_conta(usuario, dados, origem)

        if usuario.email_verificado_em is None:
            usuario.email_verificado_em = agora
        await self.escolas.registrar_aceite(convite, usuario.id, agora)
        return await self._abrir_sessao(usuario, escola, convite.papel, origem)

    async def _criar_conta(self, email: str, dados: AceitarConvite, agora: datetime) -> Usuario:
        minimo = get_limits().senha_min_caracteres
        if not dados.nome or len(dados.nome) < 2:
            raise AppError("Informe seu nome.", code="NOME_OBRIGATORIO")
        if len(dados.senha) < minimo:
            raise AppError(f"A senha precisa ter pelo menos {minimo} caracteres.", code="SENHA_CURTA")
        if not dados.aceite_termos:
            raise AppError("Para criar a conta, aceite o termo de uso.", code="TERMOS_NAO_ACEITOS")

        senha_hash = await asyncio.to_thread(hash_senha, dados.senha)
        try:
            return await self.repository.adicionar_usuario(
                Usuario(
                    email=email,
                    nome=dados.nome,
                    senha_hash=senha_hash,
                    email_verificado_em=agora,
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
