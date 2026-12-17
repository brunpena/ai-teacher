"""Políticas de escrita por papel: o banco recusa o que o papel não pode fazer (RN-02, RN-03).

A 0001 só separa escolas (policy `tenant_isolation`). Esta migration acrescenta
policies RESTRICTIVE de INSERT, UPDATE e DELETE: elas se somam (AND) ao
isolamento, então nada que já era recusado passa a ser aceito. Leitura não muda.

O papel não vem do token nem de nenhuma variável que a aplicação escolha: as
funções `rls_*` leem o vínculo ativo em `escola_membros` para o usuário em
`app.usuario_id`. Membro desativado, ou que trocou de papel, perde a escrita na
hora, mesmo com um access token ainda válido.

Quem pode escrever (além do contexto de sistema, ver abaixo):

| Tabela                  | INSERT                         | UPDATE                               | DELETE               |
|-------------------------|--------------------------------|--------------------------------------|----------------------|
| escola_membros, convites, disciplina_professores | admin | admin                          | admin                |
| disciplinas             | admin                          | admin, professor da disciplina       | admin                |
| tutores                 | admin (nasce com a disciplina), professor da disciplina | professor da disciplina | admin   |
| materiais, chunks       | professor da disciplina        | professor da disciplina              | professor da disciplina |
| matriculas              | o próprio aluno, ativa         | admin, professor da disciplina       | admin                |
| conversas               | aluno matriculado (não teste) ou professor da disciplina (teste), sempre como dono | o dono | o dono |
| mensagens               | dono da conversa               | dono da conversa                     | dono da conversa     |

O aluno, portanto, não altera tutor, material, trechos, disciplina, membros,
convites nem matrícula (nem a própria: removido não se readmite), e só escreve
nas próprias conversas.

Contexto de sistema: escola ativa sem usuário (`app.usuario_id` vazio). É o que
usam o worker de materiais e os fluxos públicos que criam o vínculo antes de o
usuário existir na escola (aceite de convite, entrada com código). Toda rota
autenticada passa por `get_tenant`, que sempre define o usuário.

`SELECT ... FOR UPDATE` também passa pelo USING das policies de UPDATE; por isso
o USING de matrículas deixa o aluno travar a própria linha (a entrada com código
faz isso) e o WITH CHECK impede que ele a altere.

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-17
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0006"
down_revision: str | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# `(select f())` vira um InitPlan: avaliado uma vez por comando, não por linha
SISTEMA = "(select rls_sistema())"
PAPEL = "(select rls_papel())"
EU = "(select rls_usuario())"
ADMIN = f"{PAPEL} = 'admin'"

FUNCOES = [
    """
    create function rls_escola() returns uuid
      language sql stable
      as $$ select nullif(current_setting('app.escola_id', true), '')::uuid $$
    """,
    """
    create function rls_usuario() returns uuid
      language sql stable
      as $$ select nullif(current_setting('app.usuario_id', true), '')::uuid $$
    """,
    """
    create function rls_sistema() returns boolean
      language sql stable
      as $$ select rls_escola() is not null and rls_usuario() is null $$
    """,
    # security definer: lê escola_membros sem passar pelo RLS (e sem recursão nas policies)
    """
    create function rls_papel() returns papel_escola
      language sql stable security definer set search_path = public, pg_temp
      as $$
        select m.papel from escola_membros m
         where m.escola_id = rls_escola() and m.usuario_id = rls_usuario() and m.ativo
      $$
    """,
    """
    create function rls_professor_da(p_disciplina uuid) returns boolean
      language sql stable security definer set search_path = public, pg_temp
      as $$
        select coalesce(rls_papel() = 'professor', false) and exists (
          select 1 from disciplina_professores dp
           where dp.disciplina_id = p_disciplina
             and dp.usuario_id = rls_usuario()
             and dp.escola_id = rls_escola()
        )
      $$
    """,
    """
    create function rls_aluno_de(p_disciplina uuid) returns boolean
      language sql stable security definer set search_path = public, pg_temp
      as $$
        select coalesce(rls_papel() = 'aluno', false) and exists (
          select 1 from matriculas mt
           where mt.disciplina_id = p_disciplina
             and mt.usuario_id = rls_usuario()
             and mt.escola_id = rls_escola()
             and mt.ativa
        )
      $$
    """,
    """
    create function rls_dono_da_conversa(p_conversa uuid) returns boolean
      language sql stable security definer set search_path = public, pg_temp
      as $$
        select exists (
          select 1 from conversas c
           where c.id = p_conversa and c.aluno_id = rls_usuario() and c.escola_id = rls_escola()
        )
      $$
    """,
]

NOMES_FUNCOES = [
    "rls_dono_da_conversa(uuid)",
    "rls_aluno_de(uuid)",
    "rls_professor_da(uuid)",
    "rls_papel()",
    "rls_sistema()",
    "rls_usuario()",
    "rls_escola()",
]

SO_ADMIN = f"{SISTEMA} or {ADMIN}"
PROFESSOR_DA_DISCIPLINA = f"{SISTEMA} or rls_professor_da(disciplina_id)"
DONO_DA_CONVERSA = f"{SISTEMA} or rls_dono_da_conversa(conversa_id)"

# tabela -> (insert check, update using, update check, delete using)
REGRAS: dict[str, tuple[str, str, str, str]] = {
    "escola_membros": (SO_ADMIN, SO_ADMIN, SO_ADMIN, SO_ADMIN),
    "convites": (SO_ADMIN, SO_ADMIN, SO_ADMIN, SO_ADMIN),
    "disciplina_professores": (SO_ADMIN, SO_ADMIN, SO_ADMIN, SO_ADMIN),
    "disciplinas": (
        SO_ADMIN,
        f"{SO_ADMIN} or rls_professor_da(id)",
        f"{SO_ADMIN} or rls_professor_da(id)",
        SO_ADMIN,
    ),
    "tutores": (
        f"{SO_ADMIN} or rls_professor_da(disciplina_id)",
        PROFESSOR_DA_DISCIPLINA,
        PROFESSOR_DA_DISCIPLINA,
        SO_ADMIN,
    ),
    "materiais": (PROFESSOR_DA_DISCIPLINA,) * 4,
    "chunks": (PROFESSOR_DA_DISCIPLINA,) * 4,
    "matriculas": (
        f"{SISTEMA} or ({PAPEL} = 'aluno' and usuario_id = {EU} and ativa)",
        # o aluno trava a própria matrícula ao entrar com código, mas não a altera
        f"{SO_ADMIN} or rls_professor_da(disciplina_id) or usuario_id = {EU}",
        f"{SO_ADMIN} or rls_professor_da(disciplina_id)",
        SO_ADMIN,
    ),
    "conversas": (
        f"{SISTEMA} or (aluno_id = {EU} and ("
        "(not teste and rls_aluno_de(disciplina_id)) or (teste and rls_professor_da(disciplina_id))))",
        f"{SISTEMA} or aluno_id = {EU}",
        f"{SISTEMA} or (aluno_id = {EU} and ("
        f"(not teste and {PAPEL} = 'aluno') or (teste and {PAPEL} = 'professor')))",
        f"{SISTEMA} or aluno_id = {EU}",
    ),
    "mensagens": (DONO_DA_CONVERSA,) * 4,
}


def _executar(*comandos: str) -> None:
    for comando in comandos:
        op.execute(comando)


def upgrade() -> None:
    _executar(*FUNCOES)
    for tabela, (insert_check, update_using, update_check, delete_using) in REGRAS.items():
        _executar(
            f"create policy papel_insert on {tabela} as restrictive for insert"
            f" with check ({insert_check})",
            f"create policy papel_update on {tabela} as restrictive for update"
            f" using ({update_using}) with check ({update_check})",
            f"create policy papel_delete on {tabela} as restrictive for delete"
            f" using ({delete_using})",
        )


def downgrade() -> None:
    for tabela in REGRAS:
        _executar(
            f"drop policy if exists papel_delete on {tabela}",
            f"drop policy if exists papel_update on {tabela}",
            f"drop policy if exists papel_insert on {tabela}",
        )
    _executar(*(f"drop function if exists {nome}" for nome in NOMES_FUNCOES))
