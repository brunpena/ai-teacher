# Material em texto (TXT, Markdown ou colado)

**Mensagem do commit:** `feat: material em texto (TXT, MD ou texto colado)`

## O que mudou
- `TIPOS_ACEITOS` passa a ser `pdf, txt, md`; TXT e MD têm `text/plain` e `text/markdown`.
- O worker lê texto em UTF-8 (com ou sem BOM) ou Windows-1252; o texto inteiro vira a página 1 nas fontes. Texto vazio vira "erro" com a mensagem do UC-13.
- Na área de envio, botão "Colar texto" abre um modal (título + texto) que gera um `.txt` e segue o mesmo envio.
- O front manda o tipo de conteúdo pela extensão (o navegador costuma mandar `.md` sem tipo) e o seletor de tipo do material passa a usar `Selecao`.
- UC-13, RF-21, RN-13 e a tabela de limites atualizados no documento de requisitos.
- Testes de TXT/MD processados e de texto vazio.
- Texto de exemplo para testar o tutor em `docs/exemplos/`.

## Por quê
Pedido para enviar conteúdo sem precisar gerar PDF. Muda o escopo do UC-13 e da RN-13, por isso o documento de requisitos foi atualizado junto.

## Arquivos principais
- `backend/app/modules/materiais/tasks.py`
- `backend/app/modules/materiais/policies.py`
- `backend/app/config/limits.py`
- `backend/tests/test_materiais.py`
- `frontend/src/componentes/materiais/modal-colar-texto.svelte`
- `frontend/src/componentes/materiais/area-envio.svelte`
- `frontend/src/lib/materiais.ts`
- `docs/UC e TR/Casos de uso e requisitos obrigatórios.md`
- `docs/exemplos/aula-teste-lacos-de-repeticao.md`
