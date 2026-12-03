# Frontend como PWA

**Mensagem do commit:** `Transforma o frontend em PWA`

## O que mudou
- Manifest do app (`aivo`, tela cheia, cores da marca) e ícones 192, 512, maskable e Apple gerados a partir do símbolo vetorial.
- Service worker nativo do SvelteKit: cacheia só os arquivos estáticos do build e nunca páginas, `/api/` ou streaming.
- Página `offline.html` com a identidade da aivo para quando não há conexão.
- Metatags de PWA e iOS no `app.html` e idioma da página em `pt-BR`.
- README com a seção "App instalável (PWA)" e o roadmap atualizado.

## Por quê
Primeiro passo para o sistema virar app: o site pode ser instalado no celular sem mudar a arquitetura. Um app nas lojas (Capacitor) fica para depois, se o PWA não bastar.

## Arquivos principais
- `frontend/static/manifest.webmanifest`
- `frontend/src/service-worker/index.ts`
- `frontend/static/offline.html`
- `frontend/static/icons/`
- `frontend/src/app.html`
