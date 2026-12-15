# Base dos componentes de UI e telas de acesso

**Mensagem do commit:** `feat(front): cn() nos componentes de ui, base dos formulários e telas de acesso`

## O que mudou
- `cn()` em `lib/classes.ts` (sobre o `tailwind-merge`): os componentes de `ui/` juntam as classes base com o `class` de quem chama, e a do chamador vence em conflito.
- `ui/estilos-campo.ts` reúne rótulo, controle, foco, erro, desabilitado e somente leitura de `Campo`, `Selecao` e `AreaTexto`; `CaixaMarcacao` refeita com estado indeterminado ("marcar todos" com parte marcada).
- Botão ganha a variante `perigo` (fundo `danger`, texto `danger-ink`) e o estado `carregando`; tokens novos `primary-ink` e `danger-ink`.
- `tokens.css`: base para controles nativos (foco, placeholder, `accent-color`, autofill, `type=file`/`search`/`number`), 16px no mobile para o iOS não dar zoom.
- Telas de acesso (login, entrar com código, convite, recuperar e redefinir senha, verificar e-mail) usam a nova `MolduraAcesso` e o `CabecalhoAcesso`, com tela cheia no mobile.
- Listas e formulários de escola, superadmin, disciplinas, conta e painéis ajustados aos componentes novos e ao mobile; credenciais da disciplina com botão de copiar.
- `theme-color` do navegador acompanha o tema escolhido; viewport com `interactive-widget=resizes-content`.
- Dependências novas: `tailwind-merge`, `pdfjs-dist` (leitor de PDF do aluno) e `@bible-strong/avatar-web`.

## Por quê
Os componentes base aceitavam `class` sem resolver conflito de utilitários, e cada formulário repetia o próprio visual de campo. Juntar isso num lugar só deixa as telas consistentes nos dois temas e no celular.

## Arquivos principais
- `frontend/src/lib/classes.ts`
- `frontend/src/componentes/ui/estilos-campo.ts`
- `frontend/src/componentes/ui/botao.svelte`, `frontend/src/componentes/ui/caixa-marcacao.svelte`
- `frontend/src/lib/styles/tokens.css`
- `frontend/src/componentes/auth/moldura-acesso.svelte`, `frontend/src/componentes/auth/cabecalho-acesso.svelte`
- `frontend/src/routes/(auth)/`
