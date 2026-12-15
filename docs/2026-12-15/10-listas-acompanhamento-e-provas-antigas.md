# Listas, materiais de acompanhamento e provas antigas

**Mensagem do commit:** `feat: acervo da disciplina com listas, acompanhamento e provas antigas`

## O que mudou
- Acervo único por disciplina: cada arquivo é enviado uma vez e o professor liga e desliga onde ele aparece (tutor, listas, acompanhamento, provas antigas) (UC-25, RF-46, RN-21).
- Migration `0005`: destinos em `materiais` (`no_tutor`, `em_listas`, `em_acompanhamento`, `em_provas_antigas`, `prova_visivel_aluno`) e `conversas.material_id`.
- `PATCH /disciplinas/{id}/materiais/{material_id}` liga e desliga destinos; sair do tutor apaga os trechos na hora e o worker não grava nada se o arquivo saiu no meio do processamento (RN-18).
- Arquivo fora do tutor não é processado, nasce "pronto" e não libera o tutor (RN-10).
- Rotas do aluno em `/materiais/publicados` (permissão `material:ver_publicados`): listas, acompanhamento e provas antigas liberadas (UC-26, RF-47, RF-49, RN-19).
- Chat com arquivo aberto: a conversa guarda o `material_id`, o prompt diz qual arquivo o aluno vê e a busca junta os trechos daquele arquivo (UC-27, RF-48); limites novos `TRECHOS_ARQUIVO_ABERTO_POR_RESPOSTA` e `SIMILARIDADE_MINIMA_ARQUIVO_ABERTO`.
- Arquivo em provas antigas conta como prova e em listas, como lista, para a RN-06 (RN-20).
- Professor: abas Material do tutor, Listas, Acompanhamento e Provas antigas (`SecaoAcervo`), com "Onde aparece", "Adicionar do acervo" e "Usar o que já existe" para arquivo repetido.
- Aluno: abas Tutor, Listas, Materiais e Provas antigas (quando houver) e o visualizador do arquivo com o aivo no canto (`ChatLateral`, `AvatarAivo`, lugar da futura cara do aivo).
- Testes: acervo em `test_materiais.py`, arquivo aberto em `test_chat.py` e rotas novas em `ROTAS_POR_ESCOLA`.
- Documento de requisitos, `backend.md`, `frontend.md` e `CLAUDE.md` (RN-01 a RN-21) atualizados.

## Por quê
O professor quer publicar listas de exercícios e materiais de acompanhamento aos alunos e guardar provas antigas, sem que tudo vire material do tutor nem tudo do tutor apareça aos alunos. Na lista, o aluno resolve com o aivo ao lado, que conhece as questões quando o arquivo está no tutor.

## Arquivos principais
- `backend/alembic/versions/0005_destinos_do_material.py`
- `backend/app/modules/materiais/` (`service.py`, `policies.py`, `controller.py`, `schemas.py`, `tasks.py`)
- `backend/app/modules/chat/` (`service.py`, `repository.py`, `controller.py`)
- `backend/app/config/limits.py`
- `frontend/src/componentes/materiais/secao-acervo.svelte`
- `frontend/src/componentes/chat/chat-lateral.svelte`, `frontend/src/componentes/chat/avatar-aivo.svelte`
- `frontend/src/routes/(professor)/disciplinas/[id]/{listas,acompanhamento,provas-antigas}/`
- `frontend/src/routes/(aluno)/minhas-disciplinas/[id]/` (layout, abas e `arquivos/[materialId]`)
- `docs/UC e TR/Casos de uso e requisitos obrigatórios.md`
