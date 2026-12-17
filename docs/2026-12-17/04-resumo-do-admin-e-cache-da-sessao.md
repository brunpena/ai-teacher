# Resumo do admin, professores na lista e cache da sessão

**Mensagem do commit:** `perf: menos chamadas à API com resumo do admin, lista com professores e cache da sessão`

## O que mudou
- Back: `GET /escolas/resumo` devolve só contagens (membros por papel, convites pendentes, disciplinas ativas), sem nome nem e-mail; entrou em `ROTAS_POR_ESCOLA` do teste de isolamento (RN-01).
- Back: `GET /disciplinas?com_professores=true` traz os professores de cada linha numa consulta só (RF-28); e-mail só para quem gerencia.
- Front: `lib/cache-sessao.ts`, cache de leituras só em memória e de um usuário só (`vincularUsuario` no AppShell, `limparCache` ao sair).
- Front: a disciplina do professor carrega uma vez no `+layout.server.ts`; as abas de acervo usam load universal (`+page.ts`) com `lib/acervo.ts` e o cache, no lugar de quatro `+page.server.ts`.
- Front: painel do admin usa o resumo; cards do aluno usam a lista com professores; `useMateriais` grava as mudanças no cache.
- Front: o renderizador de markdown (markdown-it, KaTeX, highlight.js) baixa sob demanda, com o navegador ocioso.
- Front: páginas de quem está logado e o proxy `/api` saem com `cache-control: private, no-store`.
- `docs/arquitetura/frontend.md`: seção "Chamadas ao back e cache da sessão".

## Por quê
Telas faziam uma chamada por item ou baixavam listas inteiras só para contar, e trocar de aba repetia as mesmas buscas. Agora cada dado vem uma vez, sem guardar dados do usuário em disco nem em cache compartilhado.

## Arquivos principais
- `backend/app/modules/escolas/controller.py`
- `backend/app/modules/disciplinas/service.py`
- `frontend/src/lib/cache-sessao.ts`
- `frontend/src/lib/acervo.ts`
- `frontend/src/routes/(professor)/disciplinas/[id]/+layout.server.ts`
- `frontend/src/componentes/chat/conteudo-markdown.svelte`
