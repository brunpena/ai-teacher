# Tela de login, renovação da sessão e áreas por papel

**Mensagem do commit:** `feat(front): tela de login, refresh da sessão e áreas por papel`

## O que mudou
- Tela `/login` no layout do DESIGN.md: painel de marca escuro (gradiente e ✦) e card do formulário, nos dois temas e no celular (UC-02).
- Form action do login chama a API no servidor e grava os tokens em cookies httpOnly; `?voltar=` só aceita caminhos do próprio site.
- `hooks.server.ts` renova o access token vencido (RF-03) e guarda a sessão em `locals.sessao`; requisições paralelas reaproveitam uma única renovação.
- `POST /sair` revoga a sessão na API e apaga os cookies (UC-05).
- Guardas por papel nas áreas `(aluno)`, `(professor)`, `(admin)` e no novo grupo `(superadmin)` com `/escolas` (RF-06).
- Componentes base `Botao`, `BotaoIcone`, `Campo`, `Aviso`, `AlternarTema` e `Icone`, mais `MarcaAivo`, `PainelMarca`, `FormularioLogin` e `BotaoSair`, todos na rota `/design`.
- Refresh repetido dentro da tolerância (`SESSAO_JA_RENOVADA`, vindo da API) não apaga os cookies novos que outra aba acabou de receber.

## Por quê
Continuação da fase 2: com a API de auth pronta, faltava o usuário conseguir entrar, continuar logado e cair na área do seu papel.

## Arquivos principais
- `frontend/src/routes/(auth)/login/`
- `frontend/src/lib/server/auth.ts`
- `frontend/src/lib/server/sessao.ts`
- `frontend/src/hooks.server.ts`
- `frontend/src/lib/server/acesso.ts`
- `frontend/src/componentes/ui/`
- `frontend/src/componentes/auth/`
