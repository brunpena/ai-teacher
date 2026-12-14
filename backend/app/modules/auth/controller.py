"""Rotas de autenticação. O SvelteKit chama estas rotas e guarda os tokens em cookies httpOnly.

Não usam `get_tenant`: ainda não há sessão. A escola vem do `X-Escola-Slug`
(subdomínio) e o vínculo é conferido no service antes de emitir o token. No
convite, o service prende a sessão a essa escola antes de buscar (RLS).
"""

from fastapi import APIRouter, Depends, Header, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import AccessClaims
from app.core.tenancy import get_claims
from app.database import get_db
from app.modules.auth.schemas import (
    AceitarConvite,
    CadastroPorCodigo,
    ConviteInfo,
    ConviteToken,
    EntradaPorCodigo,
    EsqueciSenha,
    ExcluirConta,
    LoginEntrada,
    MensagemOut,
    RedefinirSenha,
    ReenvioOut,
    RefreshEntrada,
    SessaoOut,
    TokenEmailEntrada,
    TokensComDisciplina,
    TokensOut,
)
from app.modules.auth.service import MSG_ESQUECI_SENHA, AuthService, Origem

router = APIRouter(prefix="/auth", tags=["auth"])


def get_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(db)


def get_origem(
    request: Request,
    escola_slug: str | None = Header(default=None, alias="X-Escola-Slug"),
    user_agent: str | None = Header(default=None),
) -> Origem:
    # O IP real chega pelo X-Forwarded-For do SvelteKit (uvicorn com --proxy-headers)
    ip = request.client.host if request.client else None
    return Origem(escola_slug=escola_slug, ip=ip, user_agent=user_agent)


@router.post("/login", response_model=TokensOut)
async def login(
    dados: LoginEntrada,
    origem: Origem = Depends(get_origem),
    service: AuthService = Depends(get_service),
):
    return await service.login(dados.email, dados.senha, origem)


@router.post("/refresh", response_model=TokensOut)
async def renovar(
    dados: RefreshEntrada,
    origem: Origem = Depends(get_origem),
    service: AuthService = Depends(get_service),
):
    return await service.renovar(dados.refresh_token, origem)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def sair(dados: RefreshEntrada, service: AuthService = Depends(get_service)):
    await service.sair(dados.refresh_token)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/convites/consultar", response_model=ConviteInfo)
async def ver_convite(
    dados: ConviteToken,
    origem: Origem = Depends(get_origem),
    service: AuthService = Depends(get_service),
):
    return await service.ver_convite(dados.token, origem)


@router.post("/convites/aceitar", response_model=TokensOut)
async def aceitar_convite(
    dados: AceitarConvite,
    origem: Origem = Depends(get_origem),
    service: AuthService = Depends(get_service),
):
    return await service.aceitar_convite(dados, origem)


@router.post("/disciplina/cadastrar", response_model=TokensComDisciplina, status_code=status.HTTP_201_CREATED)
async def cadastrar_por_codigo(
    dados: CadastroPorCodigo,
    origem: Origem = Depends(get_origem),
    service: AuthService = Depends(get_service),
):
    """UC-24 / RF-44: visitante cria a conta de aluno com o código e a senha da disciplina."""
    return await service.cadastrar_por_codigo(dados, origem)


@router.post("/disciplina/entrar", response_model=TokensComDisciplina)
async def entrar_por_codigo(
    dados: EntradaPorCodigo,
    origem: Origem = Depends(get_origem),
    service: AuthService = Depends(get_service),
):
    """UC-24: quem já tem conta (de outra escola) entra como aluno com o código da disciplina."""
    return await service.entrar_por_codigo(dados, origem)


@router.post("/senha/esqueci", response_model=MensagemOut, status_code=status.HTTP_202_ACCEPTED)
async def esqueci_senha(
    dados: EsqueciSenha,
    origem: Origem = Depends(get_origem),
    service: AuthService = Depends(get_service),
):
    """UC-03 / RF-04. Mesma resposta exista a conta ou não, para não revelar e-mails."""
    await service.esqueci_senha(dados.email, origem)
    return MensagemOut(mensagem=MSG_ESQUECI_SENHA)


@router.post("/senha/redefinir", response_model=MensagemOut)
async def redefinir_senha(dados: RedefinirSenha, service: AuthService = Depends(get_service)):
    await service.redefinir_senha(dados)
    return MensagemOut(mensagem="Senha alterada. Entre com a senha nova.")


@router.post("/email/verificar", response_model=MensagemOut)
async def verificar_email(dados: TokenEmailEntrada, service: AuthService = Depends(get_service)):
    """RF-05. Sem login: o link pode ser aberto em outro aparelho."""
    await service.verificar_email(dados.token)
    return MensagemOut(mensagem="E-mail confirmado.")


@router.post("/email/reenviar-verificacao", response_model=ReenvioOut)
async def reenviar_verificacao(
    claims: AccessClaims = Depends(get_claims),
    origem: Origem = Depends(get_origem),
    service: AuthService = Depends(get_service),
):
    return ReenvioOut(enviado=await service.reenviar_verificacao(claims, origem))


@router.post("/conta/excluir", response_model=MensagemOut)
async def excluir_conta(
    dados: ExcluirConta,
    claims: AccessClaims = Depends(get_claims),
    origem: Origem = Depends(get_origem),
    service: AuthService = Depends(get_service),
):
    """RNF-05: o usuário logado exclui a própria conta e as conversas, em todas as escolas."""
    await service.excluir_conta(claims, dados.senha, origem)
    return MensagemOut(mensagem="Sua conta foi excluída.")


@router.get("/me", response_model=SessaoOut)
async def sessao_atual(
    claims: AccessClaims = Depends(get_claims),
    service: AuthService = Depends(get_service),
):
    return await service.sessao_atual(claims)
