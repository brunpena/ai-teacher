# Vincula os CLAUDE.md ao design system

**Mensagem do commit:** `docs: vincula CLAUDE.md ao design system (DESIGN.md + identidade aivo)`

## O que mudou
- Adiciona o design system em `docs/design/` (`DESIGN.md` e `reference.png`).
- `CLAUDE.md` da raiz ganha a seção "Front-end e Design System (OBRIGATÓRIO)", que importa o `DESIGN.md`.
- Cria `CLAUDE.md` em `frontend/src/routes/` e `frontend/src/componentes/` apontando para o design system.
- Corrige no `DESIGN.md` os caminhos da identidade: `docs/identidade-visual/` e `frontend/src/lib/assets/brand/`.

## Por quê
Toda mudança de front precisa seguir o mesmo design system. Os caminhos foram ajustados para as pastas reais do repositório (a identidade fica em `docs/identidade-visual/` e o front é SvelteKit em `frontend/src/`).

## Arquivos principais
- `CLAUDE.md`
- `docs/design/DESIGN.md`
- `frontend/src/routes/CLAUDE.md`
- `frontend/src/componentes/CLAUDE.md`
