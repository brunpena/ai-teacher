# Materiais e processamento no worker

**Mensagem do commit:** `feat(materiais): envio pré-assinado, remoção e processamento no worker`

## O que mudou
- Módulo `materiais` completo: `controller`, `schemas`, `policies`, `repository`, `service` e `tasks` (UC-13, UC-14, UC-22, RF-21, RF-22, RF-23).
- Envio em dois passos: `POST /disciplinas/{id}/materiais/upload-url` valida formato, tamanho, vaga e arquivo repetido antes do envio (RN-13) e devolve a URL pré-assinada; `POST /disciplinas/{id}/materiais` confere o arquivo no storage, cria o material `pendente` e enfileira o processamento.
- Arquivo repetido (mesmo `sha256` na disciplina) responde 409 `MATERIAL_DUPLICADO` com o material existente em `dados`; com `substituir_id` o antigo é trocado pelo novo.
- Lista, status, URL de download e remoção (`DELETE`), que apaga trechos e arquivo na hora (RN-12). `MaterialService.ids_existentes` para o chat marcar fonte de material removido.
- Tarefa `processar_material` no arq: extração por página com `pymupdf4llm` (sem OCR), trechos de ~800 tokens com sobreposição de 100 sem partir bloco de código, embeddings em lote, novas tentativas até `MAX_TENTATIVAS_PROCESSAMENTO`, `erro` com a mensagem do UC-13 para PDF sem texto, parada limpa se o material for removido no meio, log do tempo entre pendente e pronto (RNF-07).
- Tutor liberado (RF-25, RN-10) passa a depender de material processado de verdade.
- `AppError` aceita `dados` extras na resposta; novo limite `ESPERA_REPROCESSAMENTO_SEGUNDOS`.
- Testes em `tests/test_materiais.py` (storage real, embeddings falsos) e rotas novas no teste de isolamento.

## Por quê
Fase 4: sem material processado o tutor não pode ser liberado nem responder com fonte. O arquivo vai direto ao storage para não passar pela API, e o processamento fica no worker porque um PDF grande leva minutos.

## Arquivos principais
- `backend/app/modules/materiais/controller.py`
- `backend/app/modules/materiais/service.py`
- `backend/app/modules/materiais/tasks.py`
- `backend/app/modules/materiais/policies.py`
- `backend/app/worker.py`
- `backend/app/core/exceptions.py`
- `backend/app/config/limits.py`
- `backend/tests/test_materiais.py`
- `docs/arquitetura/backend.md`
