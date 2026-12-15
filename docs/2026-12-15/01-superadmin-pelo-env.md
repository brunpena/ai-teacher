# Superadmin garantido pelo .env

**Mensagem do commit:** `feat(back): garante o superadmin do .env ao subir a API`

## O que mudou
- Novas variáveis `SUPERADMIN_EMAIL` e `SUPERADMIN_SENHA` em `settings.py` e no `.env.example`.
- A cada subida da API, `garantir_superadmin_do_env` cria a conta (e-mail já verificado) ou, se o e-mail já existe, marca como superadmin e reativa.
- A senha do `.env` só vale na criação: trocar a senha pela tela de conta não é desfeito na próxima subida.
- Um `insert ... on conflict` só, para várias réplicas da API não criarem a conta duas vezes.
- Senha abaixo de `SENHA_MIN_CARACTERES` ou banco fora do ar vão para o log e não impedem a API de subir.

## Por quê
Não havia como criar o primeiro superadmin sem SQL na mão, e sem ele não dá para cadastrar escolas (UC-06). Junto, as migrations foram aplicadas no banco do Supabase; a API passou a usar o usuário `ai_teacher_api` (sujeito ao RLS, RN-01) no `.env` local, que não é versionado.

## Arquivos principais
- `backend/app/modules/superadmin/service.py`
- `backend/app/modules/superadmin/repository.py`
- `backend/app/config/settings.py`
- `backend/app/main.py`
- `backend/.env.example`
