import asyncio
import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.config.limits import get_limits
from app.core.security import hash_senha
from app.database.session import get_admin_sessionmaker
from app.modules.escolas.service import EscolaService
from app.modules.estatisticas.schemas import UsoPorEscola
from app.modules.estatisticas.service import EstatisticaService
from app.modules.superadmin.repository import SuperadminRepository
from app.modules.superadmin.schemas import EscolaCadastrada, EscolaCadastrar, EscolaNaLista, EscolaOut


logger = logging.getLogger("app.superadmin")


class SuperadminService:
    """Painel global. Recebe a sessão de `get_admin_db`, que ignora o RLS."""

    def __init__(self, db_admin: AsyncSession):
        self.escolas = EscolaService(db_admin)
        self.estatisticas = EstatisticaService(db_admin)

    async def listar_escolas(self) -> list[EscolaNaLista]:
        return [
            EscolaNaLista(
                **EscolaOut.model_validate(escola).model_dump(),
                admins=admins,
                convites_admin_pendentes=convites,
            )
            for escola, admins, convites in await self.escolas.listar_com_resumo()
        ]

    async def cadastrar_escola(self, dados: EscolaCadastrar, superadmin_id: uuid.UUID) -> EscolaCadastrada:
        escola, convite, enviado = await self.escolas.cadastrar(
            dados.nome, dados.slug, dados.email_admin, criado_por=superadmin_id
        )
        return EscolaCadastrada.model_validate(
            {"escola": escola, "convite": convite, "convite_enviado": enviado}, from_attributes=True
        )

    async def uso_por_escola(self, dias: int | None) -> UsoPorEscola:
        """Custo de IA por escola e por aluno ativo (RNF-11)."""
        return await self.estatisticas.uso_por_escola(dias)


async def garantir_superadmin_do_env() -> None:
    """Na subida da API: garante o superadmin de SUPERADMIN_EMAIL e SUPERADMIN_SENHA.

    Sem as duas variáveis, não faz nada. Conta nova nasce com a senha do .env e e-mail
    verificado; conta existente só vira superadmin e é reativada (a senha não muda).
    Uma falha (banco fora do ar, senha curta) vai para o log e não impede a API de subir.
    """
    settings = get_settings()
    email = (settings.superadmin_email or "").strip().lower()
    senha = settings.superadmin_senha or ""
    if not email or not senha:
        return
    if len(senha) < get_limits().senha_min_caracteres:
        logger.error(
            "SUPERADMIN_SENHA precisa ter ao menos %s caracteres; superadmin não garantido.",
            get_limits().senha_min_caracteres,
        )
        return
    try:
        senha_hash = await asyncio.to_thread(hash_senha, senha)
        async with get_admin_sessionmaker()() as db:
            criado = await SuperadminRepository(db).garantir_superadmin(email, "Superadmin", senha_hash)
        logger.info("Superadmin %s %s.", email, "criado" if criado else "conferido")
    except Exception:
        logger.exception("Não foi possível garantir o superadmin %s.", email)
