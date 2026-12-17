# LinhaLista nas listas e rolagem dentro das Abas

**Mensagem do commit:** `Usa a LinhaLista nas linhas feitas à mão e leva a rolagem para as Abas`

## O que mudou
- `LinhaLista` ganhou `abaixo` (conteúdo embaixo do título, como o que desce no celular), `class` e o título completo no `title` quando é cortado; abaixo de 360px o ícone some.
- Linha do acervo (`item-material`, UC-14, UC-25), do envio (`item-envio`), dos alunos da disciplina (`lista-alunos`, RF-45) e do uso por escola (`lista-uso-escolas`, RNF-11) passam a usar a `LinhaLista`.
- `Abas` traz a aba aberta para dentro da tela quando as abas rolam, em qualquer página, e ganhou `bordaABorda`; a faixa não alarga mais o elemento pai.
- O layout da disciplina do professor perdeu a rolagem própria e usa `bordaABorda`.
- Exemplo de abas que rolam na rota `/design`; DESIGN.md cita a `LinhaLista` e as `Abas`.

## Por quê
Quatro componentes repetiam a linha de 56px da `LinhaLista`, e só a disciplina do professor rolava até a aba aberta; a aba do aluno e outras faixas longas ficavam fora da tela no celular.

## Arquivos principais
- `frontend/src/componentes/ui/linha-lista.svelte`
- `frontend/src/componentes/ui/abas.svelte`
- `frontend/src/componentes/materiais/item-material.svelte`
- `frontend/src/componentes/materiais/item-envio.svelte`
- `frontend/src/componentes/disciplinas/lista-alunos.svelte`
- `frontend/src/componentes/superadmin/lista-uso-escolas.svelte`
- `frontend/src/routes/(professor)/disciplinas/[id]/+layout.svelte`
