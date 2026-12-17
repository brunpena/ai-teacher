# Formatadores, modal de confirmação e erros da API unificados

**Mensagem do commit:** `refactor(front): unifica formatadores, modal de confirmação e leitura de erros da API`

## O que mudou
- `lib/formatadores.ts` passa a ser o único formatador de número, data e tamanho (RNF-15). Saem `lib/formatar.ts` e o `formatarData`/`formatarTamanho` de `lib/materiais.ts`, além dos `Intl`/`toLocaleDateString` soltos em `lista-alunos`, `lista-conversas` e na tela do convite.
- Nomes pelo formato: `formatarData` (14/12/2026), `formatarDiaMes` (14/12), `formatarDataAbreviada`, `formatarDataHoraAbreviada`, `formatarDataHoraPorExtenso`; com sufixo `DoDia` para datas `AAAA-MM-DD` sem fuso.
- `lib/periodos.ts` sai: o painel do superadmin usa o mesmo `PERIODOS_PAINEL_DIAS` de `lib/painel.ts`.
- Novo `ui/modal-confirmacao.svelte` (na rota `/design`), usado em desativar membro, remover aluno e remover arquivo. A confirmação passa a ser sempre o botão Perigo; remover aluno e remover arquivo usavam o lime primário.
- Navegador: `mensagemDoErro(e, padrao?)` em `lib/api-client.ts` substitui as 8 cópias de `e instanceof ErroApi ? ... : ...` nos hooks e telas. Erros que não são da API mostram o texto padrão, nunca a mensagem técnica.
- Servidor: `lib/server/api.ts` ganha `lerErro`, `ERRO_CONEXAO`, `pedirApi` (resultado `{ ok, dados | erro }`) e `lerDaApi` (com `naoEncontrado` para 403/404/422 virarem 404, RN-01). Saem `lib/server/dados.ts` e os dois `lerErro` duplicados de `auth.ts` e `disciplinas.ts`; as cargas de página que faziam `chamarApi` + `error()` na mão passam a usar `lerDaApi`/`pedirApi`.
- `docs/arquitetura/frontend.md` e `DESIGN.md` descrevem os novos pontos únicos.

## Por quê
Havia duas `formatarDataCurta` com o mesmo nome e resultados diferentes (14/12/2026 e 14/12), três modais de confirmação montados à mão com botões diferentes e quatro leitores do formato de erro da API. Um ponto só para cada coisa evita diferença de comportamento entre telas.

## Arquivos principais
- `frontend/src/lib/formatadores.ts`
- `frontend/src/componentes/ui/modal-confirmacao.svelte`
- `frontend/src/lib/api-client.ts`
- `frontend/src/lib/server/api.ts`
- `frontend/src/lib/server/auth.ts`
- `frontend/src/lib/server/disciplinas.ts`
- `docs/arquitetura/frontend.md`
