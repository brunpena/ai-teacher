# Envio e acompanhamento de materiais

**Mensagem do commit:** `feat(front): envio e acompanhamento de materiais`

## O que mudou
- Página `/disciplinas/[id]/materiais` no lugar do placeholder, com carga inicial no servidor (`+page.server.ts`, `chamarApi`).
- Hook `use-materiais` com listagem, envio por URL pré-assinada (pedir upload-url, PUT via XHR com progresso, registrar), polling a cada 4 s só enquanto houver material pendente/processando e remoção com confirmação.
- Componentes em `componentes/materiais/`: área de envio (arrastar e soltar, botão e tipo do material), item da lista com badge de status e mensagem de erro, item em envio com barra de progresso, modal de remoção e aviso de tutor não liberado.
- Seção "Materiais" ao final da vitrine da rota `/design`.
- Limites de tamanho e formato não ficam no front: o erro devolvido pela API é mostrado ao professor.

## Por quê
Cumpre UC-13 (enviar material), UC-14 (acompanhar processamento), RF-21, RF-22, RF-23 (remoção avisa que os trechos somem das respostas) e RF-25 (aviso quando não há material pronto). Limites seguem em `backend/app/config/limits.py` (RNF-16).

## Arquivos principais
- `frontend/src/hooks/use-materiais.svelte.ts`
- `frontend/src/componentes/materiais/`
- `frontend/src/lib/materiais.ts`
- `frontend/src/routes/(professor)/disciplinas/[id]/materiais/`
- `frontend/src/componentes/design/vitrine-componentes.svelte`
