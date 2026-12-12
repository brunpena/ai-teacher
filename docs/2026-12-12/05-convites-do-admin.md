# Convites do admin: convidar em lista, listar e reenviar

**Mensagem do commit:** `feat(escolas): admin convida professores e alunos, lista e reenvia convites`

## O que mudou
- `POST /escolas/convites` convida um ou vários e-mails com o papel `professor` ou `aluno`; cada item pode ser uma lista colada, separada por vírgula, ponto e vírgula, espaço ou quebra de linha (UC-08, RF-11).
- E-mails repetidos são ignorados. Os inválidos, os de membros ativos (RN-14) e os que já têm convite pendente voltam em `recusados`, com o motivo, sem impedir os outros.
- Convidar de novo um e-mail com convite vencido renova o mesmo convite, com link, prazo e papel novos (RF-12).
- `GET /escolas/convites` lista os convites da escola com a situação de cada um (`pendente`, `aceito`, `expirado`), com filtro opcional `?status=` (RF-12).
- `POST /escolas/convites/{id}/reenviar` gera um link novo e reabre o prazo (RN-09); o link antigo para de funcionar. Convite aceito ou e-mail que já virou membro dão 409.
- Convidar e reenviar exigem `membro:convidar` e listar exige `membro:ver` (só o admin). A sessão fica presa à escola do subdomínio, e o convite de outra escola dá 404 (RN-01). A rota entrou em `ROTAS_POR_ESCOLA`.
- Migration `0003`: índice único que permite um só convite em aberto por e-mail em cada escola.
- Novo limite `MAX_CONVITES_POR_ENVIO` (padrão 200) no `limits.py`, no `.env.example` e na tabela de limites (RNF-16).
- `tests/test_convites_admin.py` com 16 testes. Em `tests/test_convites.py`, cada caso de validação passou a usar um e-mail próprio, por causa do índice novo.

## Por quê
Depois do primeiro admin, a escola precisa trazer professores e alunos. Sem os convites do admin, só o superadmin conseguia colocar alguém numa escola.

## Arquivos principais
- `backend/app/modules/escolas/controller.py`
- `backend/app/modules/escolas/service.py`
- `backend/app/modules/escolas/repository.py`
- `backend/app/modules/escolas/schemas.py`
- `backend/app/modules/escolas/policies.py`
- `backend/alembic/versions/0003_convite_pendente_unico.py`
- `backend/app/config/limits.py`
- `backend/tests/test_convites_admin.py`
