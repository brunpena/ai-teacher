# Alinha o front ao DESIGN.md

**Mensagem do commit:** `feat(front): aplica os tokens do DESIGN.md com Tailwind v4 e tema claro`

## O que mudou
- Instala Tailwind v4 (`@tailwindcss/vite`) e Inter (`@fontsource-variable/inter`) no frontend.
- `tokens.css` passa a ter os tokens semânticos do DESIGN.md (temas claro e escuro) no lugar do tema escuro antigo.
- Tema claro como padrão, com `.dark` controlado por `store/store-tema.svelte.ts` e aplicado no `app.html` antes da pintura.
- Cria a rota `/design` (style guide) com os tokens dos dois temas, a tipografia e o gradiente.
- Seção 9 do DESIGN.md reescrita para SvelteKit (sem Next.js, shadcn, next-themes e Recharts).
- README da identidade e arquitetura do front atualizados (tema claro padrão, Tailwind, tokens).

## Por quê
O DESIGN.md é a fonte da verdade do front, mas o projeto ainda usava o tema escuro antigo, não tinha Tailwind e a documentação citava Next.js. Agora código e docs seguem o mesmo caminho.

## Arquivos principais
- `frontend/src/lib/styles/tokens.css`
- `frontend/src/store/store-tema.svelte.ts`
- `frontend/src/routes/design/+page.svelte`
- `frontend/src/componentes/design/painel-tokens.svelte`
- `docs/design/DESIGN.md`
