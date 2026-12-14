# Painel da disciplina, retenção das conversas e exclusão de conta

**Mensagem do commit:** `feat(estatisticas): painel da disciplina, uso por escola, retenção e exclusão de conta`

## O que mudou
- Módulo `estatisticas`: `GET /disciplinas/{id}/painel?dias=7|30` com alunos ativos, perguntas (só perguntas novas, RN-15), respostas sem fonte, avaliações, perguntas por dia com todos os dias do período no fuso de Brasília, assuntos mais perguntados, perguntas sem fonte e respostas avaliadas negativamente (UC-16, RF-38, RF-39). Admin e professor atribuído; conversas de teste nunca entram.
- RN-08: a resposta do painel não tem nome, e-mail nem id de aluno, conversa ou mensagem; teste varre o JSON.
- `GET /superadmin/uso?dias=7|30`: tokens de entrada e saída, alunos ativos e tokens por aluno ativo de cada escola (RNF-11).
- `app/modules/chat/tasks.py`: `apagar_conversas_vencidas` apaga as conversas das disciplinas arquivadas há mais de `RETENCAO_CONVERSAS_DIAS`, em todas as escolas, e registra quantas por escola (RN-17). Agendada no `cron_jobs` do worker, todo dia às 3h de Brasília.
- `POST /auth/conta/excluir` `{senha}`: confere a senha (limite do login), recusa superadmin e último admin ativo, apaga conversas, matrículas, atribuições, vínculos, sessões, tokens de e-mail e convites para o e-mail, anonimiza a conta e agenda o e-mail de confirmação (RNF-05).
- Testes: `test_painel.py`, `test_retencao.py`, `test_excluir_conta.py`; rota do painel em `ROTAS_POR_ESCOLA`.

## Por quê
Fecha a fase 6: o professor vê onde a turma tem dúvida sem identificar ninguém, o superadmin acompanha o custo de IA, as conversas não ficam guardadas para sempre e o usuário pode apagar a própria conta (LGPD). Os números do painel vêm das mensagens; como o painel só olha os últimos 7 ou 30 dias e a retenção só apaga conversas de disciplinas arquivadas há 180 dias, nada do período do painel é apagado.

## Arquivos principais
- `backend/app/modules/estatisticas/`
- `backend/app/modules/chat/tasks.py`
- `backend/app/worker.py`
- `backend/app/modules/auth/service.py`
- `backend/app/modules/auth/repository.py`
- `backend/app/modules/superadmin/controller.py`
- `backend/tests/test_painel.py`
- `backend/tests/test_retencao.py`
- `backend/tests/test_excluir_conta.py`
- `docs/arquitetura/backend.md`
