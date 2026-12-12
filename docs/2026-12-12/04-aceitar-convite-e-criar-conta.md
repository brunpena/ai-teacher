# Aceitar convite e criar conta

**Mensagem do commit:** `feat(auth): aceite de convite com criação de conta`

## O que mudou
- `POST /auth/convites/consultar` mostra escola, e-mail, papel e se a conta já existe; `POST /auth/convites/aceitar` cria a conta (ou confirma a existente), entra na escola e já devolve a sessão (UC-01, RF-01).
- O token vai no corpo, não na URL, para não aparecer em logs de acesso.
- A escola vem do subdomínio e o convite é buscado sob o RLS dela: um link de outra escola dá `CONVITE_INVALIDO` (RN-01).
- Convite vencido dá 410 `CONVITE_EXPIRADO`, convite usado dá 409 `CONVITE_JA_ACEITO`, e a conta é sempre a do e-mail convidado (RN-09).
- Conta nova exige nome, senha com `SENHA_MIN_CARACTERES` (novo limite, padrão 8) e aceite do termo de uso, guardado na nova coluna `usuarios.termos_aceitos_em` (RNF-04, migration `0002`).
- O e-mail já fica verificado, porque o link chegou nele (RF-05).
- Conta existente confirma com a senha atual; erros contam no mesmo limite do login (RNF-03). O nome da conta não muda.
- Membro ativo recebe 409 `JA_E_MEMBRO`; membro desativado volta com o papel do convite (RN-14, RF-16).
- `tests/test_convites.py` com 16 testes.

## Por quê
O primeiro admin recebia o convite, mas não tinha como criar a conta. Com o aceite, o fluxo do UC-06 fecha de ponta a ponta: escola criada, e-mail enviado, conta criada e login.

## Arquivos principais
- `backend/app/modules/auth/service.py`
- `backend/app/modules/auth/controller.py`
- `backend/app/modules/auth/schemas.py`
- `backend/app/modules/escolas/service.py`
- `backend/app/modules/escolas/repository.py`
- `backend/alembic/versions/0002_termos_aceitos.py`
- `backend/app/config/limits.py`
- `backend/tests/test_convites.py`
