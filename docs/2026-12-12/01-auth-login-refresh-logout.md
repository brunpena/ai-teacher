# Login, refresh e logout no backend

**Mensagem do commit:** `feat(auth): login, refresh com rotação, logout e arquivo de limites`

## O que mudou
- `config/limits.py` com todos os limites do documento de requisitos (RNF-16); os prazos dos tokens saíram de `settings.py`.
- Módulo `escolas` com os models de `escolas`, `escola_membros` e `convites` e a busca do papel ativo do usuário na escola.
- Módulo `auth` com `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout` e `GET /auth/me` (UC-02, UC-05, RF-02, RF-03, RNF-01).
- Login com mensagem genérica para senha errada, conta inexistente, conta de outra escola e membro desativado; aviso próprio para escola suspensa (UC-02).
- Bloqueio de 5 tentativas erradas por minuto por e-mail e IP, com contador no Redis (RNF-03).
- Refresh com rotação: o token trocado é revogado. Se reaparecer dentro da tolerância (corrida entre abas), responde `SESSAO_JA_RENOVADA`; depois dela, todas as sessões do usuário caem.
- Superadmin entra sem escola (painel global); os outros papéis precisam do subdomínio de uma escola em que são membros.
- `tests/test_auth.py` (16 testes) e `tests/apoio.py` com os utilitários que o teste de isolamento já usava.

## Por quê
Primeiro passo da fase 2 (Auth e escolas) da ordem de implementação. Sem sessão real nenhuma das telas por papel funciona. Os testes cobrem o "como medir" do RNF-03.

## Arquivos principais
- `backend/app/config/limits.py`
- `backend/app/modules/auth/`
- `backend/app/modules/escolas/`
- `backend/app/core/rate_limit.py`
- `backend/tests/test_auth.py`
