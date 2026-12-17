# Políticas de escrita por papel no banco

**Mensagem do commit:** `feat(back): banco recusa escrita fora do papel com RLS por papel`

## O que mudou
- Migration `0006_politicas_por_papel.py`: policies RLS `RESTRICTIVE` de INSERT, UPDATE e DELETE, somadas ao `tenant_isolation`, para membros, convites, disciplinas, professores, tutores, materiais, trechos, matrículas, conversas e mensagens.
- Funções `rls_papel()`, `rls_professor_da()`, `rls_aluno_de()` e `rls_dono_da_conversa()` (`security definer`) leem o vínculo ativo no banco, não o papel do token: membro desativado perde a escrita na hora.
- Contexto de sistema (escola ativa sem usuário) continua liberado para o worker e para os fluxos públicos (aceite de convite, entrada com código).
- `tests/test_politicas_papel.py`: um caso por tabela e papel; `test_membros.py` ajustado (admin desativado com token válido não escreve mais).
- `docs/arquitetura/multi-escola.md` descreve a terceira camada de permissões e o que tabela nova precisa ganhar.

## Por quê
Se uma rota esquecer a checagem de permissão, o banco recusa mesmo assim (RN-02, RN-03). É a mesma ideia do RLS por escola (RN-01), agora também para o papel dentro da escola.

## Arquivos principais
- `backend/alembic/versions/0006_politicas_por_papel.py`
- `backend/tests/test_politicas_papel.py`
- `docs/arquitetura/multi-escola.md`
