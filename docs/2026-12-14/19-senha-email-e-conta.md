# Recuperar senha, verificar e-mail e minha conta

**Mensagem do commit:** `feat(front): recuperar senha, verificar e-mail e minha conta`

## O que mudou
- `/esqueci-senha`: pede o e-mail e chama `POST /auth/senha/esqueci`; mostra a mensagem da API, a mesma exista a conta ou não (UC-03, RF-04).
- `/redefinir-senha/[token]`: lê o token do caminho, pede senha e confirmação e chama `POST /auth/senha/redefinir`; token inválido, usado ou vencido mostra o motivo e um link para pedir outro (UC-03).
- `/verificar-email/[token]`: confirma o e-mail ao abrir o link (`POST /auth/email/verificar`); erro mostra o motivo e, se houver sessão, permite pedir um novo link (`POST /auth/email/reenviar-verificacao`) (RF-05).
- `/conta` no grupo `(conta)`: exige sessão de qualquer papel e usa a navegação do papel (ou do painel global do superadmin). Mostra nome, e-mail, papel, escola, tema e sair; reenvio de confirmação quando o e-mail não está confirmado; exclusão da conta com modal que pede a senha atual e explica o que é apagado (RNF-05). Em sucesso, apaga os cookies e vai para `/login`.
- Link "Esqueci minha senha" na tela de login.
- `lib/server/auth.ts`: chamadas de servidor para as ações de conta, com o token no corpo. `lib/server/acesso.ts` ganhou `exigirSessao`.

## Por quê
UC-03, RF-04 e RF-05 são obrigatórios e a API já estava pronta. A conta do usuário é o ponto de exclusão da RNF-05, que precisa ser acessível a qualquer papel.

Caminhos dos links no backend (`auth/service.py`): `/redefinir-senha/{token}` e `/verificar-email/{token}`, com o token no caminho e não na query string. As rotas seguem esse formato.

## Arquivos principais
- `frontend/src/routes/(auth)/esqueci-senha/`
- `frontend/src/routes/(auth)/redefinir-senha/[token]/`
- `frontend/src/routes/(auth)/verificar-email/[token]/`
- `frontend/src/routes/(conta)/`
- `frontend/src/lib/server/auth.ts`
- `frontend/src/lib/server/acesso.ts`
- `frontend/src/componentes/auth/formulario-login.svelte`
