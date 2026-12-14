# Schema, models, permissões e limites das fases 3 a 6

**Mensagem do commit:** `feat(banco): migration 0004, models e permissões das disciplinas, materiais e chat`

## O que mudou
- Migration `0004`: `disciplinas` ganha `codigo_acesso` (único na escola, com backfill), `senha_acesso_hash`, `entradas_abertas` e `arquivada_em` (RF-15, RF-45, RN-16, RN-17); disciplinas antigas ganham o tutor padrão.
- `matriculas` ganha `ativa` e `removida_em` (RF-45, RN-02); `materiais` ganha `sha256` (UC-13); `conversas` ganha `teste` (UC-15); `mensagens` ganha `pergunta_nova`, `pergunta_reescrita` e `assunto` (RF-38, RF-42, RF-43).
- A view `estatisticas_disciplina` ignora conversas de teste e só conta como pergunta o que não é continuação (RN-15). Downgrade completo.
- Models de todas as tabelas: `Disciplina`, `DisciplinaProfessor`, `Matricula`, `Tutor`, `Material`, `Chunk` (pgvector) e `Conversa`, `Mensagem`.
- Esqueleto do `materiais` com `MaterialService.disciplina_tem_material_pronto` (RN-10).
- Permissões novas (`disciplina:arquivar`, `disciplina:atribuir_professor`, `disciplina:acesso`, `disciplina:entrar`, `tutor:ver`, `tutor:testar`, `material:remover`); o admin deixa de configurar tutor e enviar material.
- Limites novos em `limits.py` e na tabela do doc de UC; a validade da URL de upload sai do `storage.py` para `VALIDADE_URL_UPLOAD_MINUTOS` (RNF-16).
- RF-15: a senha é vista ao ser gerada e pode ser trocada a qualquer momento (fica só o hash, RN-16).

## Por quê
As fases 3 a 6 vão ser feitas em paralelo por módulos diferentes. Com o schema, os models e as permissões definidos antes, nenhum módulo precisa criar migration e todos usam o mesmo contrato.

## Arquivos principais
- `backend/alembic/versions/0004_disciplinas_materiais_chat.py`
- `backend/app/modules/disciplinas/models.py`
- `backend/app/modules/materiais/models.py`
- `backend/app/modules/materiais/service.py`
- `backend/app/modules/chat/models.py`
- `backend/app/core/permissions.py`
- `backend/app/config/limits.py`
- `docs/UC e TR/Casos de uso e requisitos obrigatórios.md`
