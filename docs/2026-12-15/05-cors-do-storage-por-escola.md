# CORS do storage aceita o subdomínio das escolas

**Mensagem do commit:** `fix(back): CORS do storage aceita o subdomínio das escolas`

## O que mudou
- `garantir_bucket` libera `http://localhost:5173` e `http://*.localhost:5173` (derivados do `FRONTEND_URL`).

## Por quê
O envio direto do navegador ao storage (UC-13) falhava em toda escola: o CORS só aceitava o endereço sem subdomínio, e cada escola usa o próprio (`utfpr-cm.localhost:5173`). Em produção, o R2 precisa da regra equivalente (`https://*.aivo.app`) no painel.

## Arquivos principais
- `backend/app/core/storage.py`
