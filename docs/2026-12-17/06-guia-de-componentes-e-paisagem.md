# Guia de componentes e celular deitado

**Mensagem do commit:** `docs(design): guia de componentes e ícones e layout do celular deitado`

## O que mudou
- `docs/design/COMPONENTES.md`: como construir componentes e ícones (princípios, peso e carregamento, organização, ícones próprios, mobile e orientação, checklist).
- `DESIGN.md` e `CLAUDE.md` apontam para o guia; o motivo ✦ é sempre SVG (`Icone nome="marca"` ou `MotivoMarca`), nunca o caractere.
- `MOBILE.md`, seção 5.1: celular deitado (largura de desktop, pouca altura).
- AppShell e IconRail: abaixo de 560px de altura a moldura encolhe a margem e o rail fica compacto e rola por dentro. O AppShell também passa a ligar o cache da sessão ao usuário logado (`vincularUsuario`).

## Por quê
Com o celular deitado, o layout de desktop cortava os itens do rail. E as regras de como montar componentes e ícones estavam espalhadas; agora ficam num lugar só.

## Arquivos principais
- `docs/design/COMPONENTES.md`
- `docs/design/MOBILE.md`
- `frontend/src/componentes/layout/app-shell.svelte`
- `frontend/src/componentes/layout/icon-rail.svelte`
