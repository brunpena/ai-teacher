import uuid
from collections import Counter
from datetime import datetime

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models import Sessao, TokenEmail, Usuario
from app.modules.chat.models import Conversa
from app.modules.disciplinas.models import DisciplinaProfessor, Matricula
from app.modules.escolas.models import Convite, EscolaMembro


class AuthRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ---------- Usuários ----------

    async def obter_usuario(self, usuario_id: uuid.UUID) -> Usuario | None:
        return await self.db.get(Usuario, usuario_id)

    async def obter_usuario_por_email(self, email: str) -> Usuario | None:
        return await self.db.scalar(select(Usuario).where(Usuario.email == email))

    async def obter_usuario_travado(self, usuario_id: uuid.UUID) -> Usuario | None:
        return await self.db.scalar(select(Usuario).where(Usuario.id == usuario_id).with_for_update())

    async def adicionar_usuario(self, usuario: Usuario) -> Usuario:
        self.db.add(usuario)
        await self.db.flush()
        return usuario

    # ---------- Sessões ----------

    async def obter_sessao_por_hash(self, token_hash: str) -> Sessao | None:
        # `for update`: dois refresh simultâneos com o mesmo token não geram dois pares
        return await self.db.scalar(
            select(Sessao).where(Sessao.token_hash == token_hash).with_for_update()
        )

    async def adicionar_sessao(self, sessao: Sessao) -> Sessao:
        self.db.add(sessao)
        await self.db.flush()
        return sessao

    async def revogar_sessoes_do_usuario(self, usuario_id: uuid.UUID, agora: datetime) -> None:
        await self.db.execute(
            update(Sessao)
            .where(Sessao.usuario_id == usuario_id, Sessao.revogada_em.is_(None))
            .values(revogada_em=agora)
        )

    # ---------- Tokens de e-mail (verificação e recuperação) ----------

    async def adicionar_token_email(self, token: TokenEmail) -> TokenEmail:
        self.db.add(token)
        await self.db.flush()
        return token

    async def obter_token_email_por_hash(self, token_hash: str, tipo: str) -> TokenEmail | None:
        # `for update`: duas abas com o mesmo link não usam o token duas vezes
        return await self.db.scalar(
            select(TokenEmail)
            .where(TokenEmail.token_hash == token_hash, TokenEmail.tipo == tipo)
            .with_for_update()
        )

    async def invalidar_tokens_email(
        self, usuario_id: uuid.UUID, tipos: tuple[str, ...], agora: datetime
    ) -> None:
        """Marca como usados os tokens ainda abertos: só o link mais novo funciona."""
        await self.db.execute(
            update(TokenEmail)
            .where(
                TokenEmail.usuario_id == usuario_id,
                TokenEmail.tipo.in_(tipos),
                TokenEmail.usado_em.is_(None),
            )
            .values(usado_em=agora)
        )

    # ---------- Exclusão de conta (RNF-05). Atravessa escolas: só na sessão sem RLS ----------

    async def escolas_sem_outro_admin(self, usuario_id: uuid.UUID) -> list[uuid.UUID]:
        """Escolas em que o usuário é o único admin ativo.

        Trava os vínculos de admin dessas escolas: uma exclusão e uma desativação
        ao mesmo tempo não deixam a escola sem admin.
        """
        escolas = list(
            await self.db.scalars(
                select(EscolaMembro.escola_id).where(
                    EscolaMembro.usuario_id == usuario_id,
                    EscolaMembro.papel == "admin",
                    EscolaMembro.ativo.is_(True),
                )
            )
        )
        if not escolas:
            return []
        admins = await self.db.scalars(
            select(EscolaMembro.escola_id)
            .where(
                EscolaMembro.escola_id.in_(escolas),
                EscolaMembro.papel == "admin",
                EscolaMembro.ativo.is_(True),
            )
            .with_for_update()
        )
        por_escola = Counter(admins)
        return [escola for escola in escolas if por_escola[escola] <= 1]

    async def apagar_dados_do_usuario(self, usuario_id: uuid.UUID, email: str) -> dict[str, int]:
        """Conversas (mensagens em cascata), matrículas, vínculos, sessões, tokens de e-mail
        e convites para o e-mail, em todas as escolas. Devolve quantas linhas saíram de cada tabela.

        A linha de `usuarios` fica (anonimizada pelo service): disciplinas, convites e
        materiais criados pela pessoa apontam para ela.
        """
        apagadas: dict[str, int] = {}
        for nome, comando in (
            ("conversas", delete(Conversa).where(Conversa.aluno_id == usuario_id)),
            ("matriculas", delete(Matricula).where(Matricula.usuario_id == usuario_id)),
            (
                "disciplina_professores",
                delete(DisciplinaProfessor).where(DisciplinaProfessor.usuario_id == usuario_id),
            ),
            ("escola_membros", delete(EscolaMembro).where(EscolaMembro.usuario_id == usuario_id)),
            ("convites", delete(Convite).where(Convite.email == email)),
            ("sessoes", delete(Sessao).where(Sessao.usuario_id == usuario_id)),
            ("tokens_email", delete(TokenEmail).where(TokenEmail.usuario_id == usuario_id)),
        ):
            apagadas[nome] = (await self.db.execute(comando)).rowcount
        return apagadas

    async def commit(self) -> None:
        await self.db.commit()
