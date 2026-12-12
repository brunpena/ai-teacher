# Superadmin cadastra escola e convida o primeiro admin

**Mensagem do commit:** `feat(superadmin): cadastro de escola com convite do primeiro admin`

## O que mudou
- Novo módulo `superadmin` com `POST /superadmin/escolas` (nome, subdomínio e e-mail do admin) e `GET /superadmin/escolas`, os dois com `require_superadmin` e `get_admin_db` (UC-06, RF-10).
- `EscolaService.cadastrar` cria a escola e o convite de admin numa transação só; o limite de mensagens da escola vem do `limits.py` (RNF-16).
- O convite guarda só o hash do token e vence em `VALIDADE_CONVITE_DIAS` (RN-09). O link vai por e-mail para `https://<slug>.<front>/convite/<token>`.
- Subdomínio reservado (`www`, `admin`, `api`) ou já usado é recusado com 409 (`SLUG_RESERVADO`, `SLUG_EM_USO`).
- Novo `core/email.py`: `agendar_email` enfileira a tarefa `enviar_email`, e o próprio worker envia por SMTP (`smtplib`, sem provedor de API). Aceita STARTTLS (587), SSL (465) e login; em produção `SMTP_HOST` é obrigatório. Sem host (dev), o e-mail vai para o log.
- Falha temporária no SMTP (conexão, timeout, 4xx) volta para a fila com espera crescente (`ESPERA_REENVIO_EMAIL_SEGUNDOS`); recusa definitiva (5xx) só fica no log.
- Mailpit no docker compose: recebe os e-mails do dev em `http://localhost:8025`. O pacote `resend` saiu do `requirements.txt` e o `render.yaml` passa a pedir as variáveis `SMTP_*`.
- Se a fila falhar, a escola continua criada e a resposta traz `convite_enviado: false`, para reenviar depois (RF-12).
- A lista mostra, por escola, quantos admins ativos ela tem e quantos convites de admin estão pendentes.
- Colunas de data do model `Convite` e `Escola` passam a ser `timestamptz` no SQLAlchemy, como na migration.
- `tests/test_email.py` com 11 testes do envio SMTP (servidor falso) e `tests/test_superadmin.py` com 12 testes: acesso, cadastro, hash do token no banco, slugs recusados, dados inválidos, falha na fila, lista e link.

## Por quê
Sem cadastro de escola, toda escola nova precisava de SQL manual. Este é o primeiro passo dos convites: o primeiro admin recebe o link e, no próximo passo, cria a conta (UC-01) e convida os demais (UC-08).

## Arquivos principais
- `backend/app/modules/superadmin/`
- `backend/app/modules/escolas/service.py`
- `backend/app/modules/escolas/schemas.py`
- `backend/app/modules/escolas/repository.py`
- `backend/app/modules/escolas/policies.py`
- `backend/app/core/email.py`
- `backend/app/worker.py`
- `backend/app/config/settings.py`
- `backend/tests/test_superadmin.py`
- `backend/tests/test_email.py`
- `infra/docker-compose.yml`
- `infra/render.yaml`
