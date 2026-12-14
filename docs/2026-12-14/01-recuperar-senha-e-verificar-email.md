# Recuperação de senha e verificação de e-mail

**Mensagem do commit:** `feat(auth): recuperação de senha e verificação de e-mail`

## O que mudou
- `POST /auth/senha/esqueci` {email}: responde sempre 202 com a mesma mensagem; se a conta está ativa e pode entrar naquele endereço (membro ativo da escola do `X-Escola-Slug` ou, sem escola, superadmin), grava o hash de um token de recuperação e enfileira o e-mail com `/redefinir-senha/{token}` (UC-03, RF-04).
- `POST /auth/senha/redefinir` {token, senha}: token inexistente 404, usado 409, vencido 410; senha com `senha_min_caracteres`; troca o hash, marca o token como usado, invalida os outros tokens de e-mail do usuário, revoga todas as sessões e marca o e-mail como verificado.
- `POST /auth/email/verificar` {token} marca `email_verificado_em`; `POST /auth/email/reenviar-verificacao` (logado) gera um link novo e invalida o anterior (RF-05). `enviar_verificacao` fica pronto para o cadastro pelo código da disciplina (UC-24).
- Limite de pedidos de e-mail de conta por e-mail e IP no Redis, escopo `email-conta`, contando todo pedido (exista a conta ou não), no mesmo mecanismo do login (RNF-03).
- Novos limites em `limits.py`, `.env.example` e na tabela do documento de UC: `VALIDADE_RECUPERACAO_SENHA_MINUTOS` (60), `VALIDADE_VERIFICACAO_EMAIL_HORAS` (48), `PEDIDOS_EMAIL_CONTA` (5) e `JANELA_PEDIDOS_EMAIL_SEGUNDOS` (3600) (RNF-16).
- UC-03 detalhado no documento de casos de uso.
- Testes em `backend/tests/test_senha_e_email.py`.

## Por quê
UC-03, RF-04 e RF-05 são obrigatórios. Os tokens vão no corpo da requisição e só o hash fica no banco; a resposta igual e o limite que conta todo pedido evitam revelar quais e-mails têm conta.

## Arquivos principais
- `backend/app/modules/auth/service.py`
- `backend/app/modules/auth/controller.py`
- `backend/app/modules/auth/repository.py`
- `backend/app/modules/auth/schemas.py`
- `backend/app/config/limits.py`
- `backend/.env.example`
- `backend/tests/test_senha_e_email.py`
- `docs/UC e TR/Casos de uso e requisitos obrigatórios.md`
