# Tela de aceite do convite

**Mensagem do commit:** `feat(front): tela de aceite do convite`

## O que mudou
- Nova rota `/convite/[token]` (UC-01, RF-01): o `load` do servidor consulta o convite em `POST /auth/convites/consultar`, com o token no corpo e nunca na URL da API.
- Convite inválido, vencido ou já usado mostra um estado de erro em pt-BR, com o caminho seguinte: pedir convite novo à escola ou ir para o login.
- Conta nova: e-mail (só leitura), escola e papel, nome, senha (dica de 8 caracteres; quem valida é o backend, RNF-04) e aceite do termo de uso.
- Conta existente: explica que a pessoa já tem conta e pede só a senha atual.
- A form action chama `POST /auth/convites/aceitar`, grava os cookies httpOnly como o login (RNF-12, RNF-13) e redireciona para a área do papel com `inicioDaSessao`.
- Erros do backend aparecem junto ao campo (`NOME_OBRIGATORIO`, `SENHA_CURTA`, `CREDENCIAIS_INVALIDAS`, `TERMOS_NAO_ACEITOS`) ou no topo do formulário; o botão fica em carregando durante o envio.
- Novo componente `CaixaMarcacao` e suporte a `href` no `Botao`; ambos aparecem na rota `/design`.
- `#lib/server/auth.ts` ganhou `consultarConvite` e `aceitarConvite`, reaproveitando `postJson`, `lerErro` e `gravarTokens` do login.
- Interface toda em português do Brasil (RNF-15); a página usa `no-store`, `noindex` e `referrer: no-referrer` por causa do token na URL.

## Por quê
O convite é a porta de entrada de professores e alunos (UC-01). A tela segue o layout do login e reaproveita o fluxo de sessão para não duplicar código de autenticação.

## Arquivos principais
- `frontend/src/routes/(auth)/convite/[token]/+page.server.ts`
- `frontend/src/routes/(auth)/convite/[token]/+page.svelte`
- `frontend/src/componentes/auth/formulario-convite.svelte`
- `frontend/src/componentes/auth/convite-indisponivel.svelte`
- `frontend/src/componentes/ui/caixa-marcacao.svelte`
- `frontend/src/componentes/ui/botao.svelte`
- `frontend/src/lib/server/auth.ts`
- `frontend/src/tipos/auth.ts`
- `frontend/src/componentes/design/vitrine-componentes.svelte`
