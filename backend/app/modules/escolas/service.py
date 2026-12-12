import logging
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import Row
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_limits
from app.core.email import Email, agendar_email, link_da_escola
from app.core.exceptions import ConflictError
from app.core.security import gerar_token_opaco
from app.database import definir_escola_ativa
from app.modules.escolas.models import Convite, Escola
from app.modules.escolas.policies import slug_reservado, vinculo_permite_entrar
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

    # ---------- Convites ----------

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
