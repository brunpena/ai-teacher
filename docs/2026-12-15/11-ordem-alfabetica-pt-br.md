# Ordem alfabética do português nas listas de nomes

**Mensagem do commit:** `fix(back): listas por nome em ordem alfabética do português em qualquer banco`

## O que mudou
- Novo `core/ordenacao.py` com `por_nome()`, que ordena pela collation ICU `pt-BR-x-icu` (vem no Postgres do Docker e no Supabase).
- Membros da escola (UC-08), disciplinas, professores da disciplina e alunos matriculados usam `por_nome()` no lugar de `lower(nome)`.
- `test_membros.py`: a listagem confere a ordem exata e um teste novo garante acento junto da letra base e maiúscula sem efeito ("Ágata" antes de "Ana").
- `.gitignore` ignora `.claude/worktrees/`.

## Por quê
A ordem dependia da collation padrão do banco, que muda com a versão da glibc: o teste de membros passava no Docker e falhava no Supabase, e uma collation `C` jogaria nomes com acento para o fim da lista.

## Arquivos principais
- `backend/app/core/ordenacao.py`
- `backend/app/modules/escolas/repository.py`
- `backend/app/modules/disciplinas/repository.py`
- `backend/tests/test_membros.py`
