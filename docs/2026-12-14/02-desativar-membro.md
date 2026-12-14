# Admin lista, desativa e reativa membros

**Mensagem do commit:** `feat(escolas): admin lista, desativa e reativa membros`

## O que mudou
- `GET /escolas/membros` lista os membros da escola ativa (usuario_id, nome, e-mail, papel, ativo, criado_em), com filtros `?papel=` e `?ativo=`, ordenados por nome (UC-08, RF-16).
- `POST /escolas/membros/{usuario_id}/desativar` e `/reativar` mudam só a coluna `ativo`; conversas e matrículas ficam intactas.
- Membro de outra escola ou inexistente dá 404 (RN-01); o admin não desativa a si mesmo (`NAO_PODE_DESATIVAR_A_SI_MESMO`) nem o último admin ativo (`ULTIMO_ADMIN`); repetir a ação é idempotente (200).
- Ao desativar, as sessões (refresh tokens) do usuário abertas nessa escola são revogadas; as de outras escolas continuam.
- As regras puras ficam em `escolas/policies.py` (`motivo_para_nao_desativar`).
- `/escolas/membros` entra em `ROTAS_POR_ESCOLA` do teste de isolamento; novos testes em `tests/test_membros.py`.

## Por quê
O admin precisa tirar o acesso de quem saiu da escola sem perder o histórico (RF-16). O login e o refresh já recusam membro inativo (RN-14); o acesso já aberto cai no próximo refresh, em até `ACCESS_TOKEN_EXPIRE_MINUTES`.

## Arquivos principais
- `backend/app/modules/escolas/controller.py`
- `backend/app/modules/escolas/service.py`
- `backend/app/modules/escolas/repository.py`
- `backend/app/modules/escolas/policies.py`
- `backend/app/modules/escolas/schemas.py`
- `backend/tests/test_membros.py`
- `backend/tests/test_isolamento.py`
