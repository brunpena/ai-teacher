# CLAUDE.md

Instruções para o Claude neste repositório.

## Projeto

Professor IA: tutor de IA baseado no material do professor (RAG). Visão geral, stack e arquitetura estão no [README.md](README.md).

- `backend/`: FastAPI (Python), ambiente virtual em `backend/.venv`
- `frontend/`: SvelteKit + TypeScript
- `npm run dev` na raiz sobe API, worker e front juntos (via `concurrently`); o worker precisa do Redis do Docker

## Casos de uso e requisitos (obrigatório)

O escopo do produto está em [docs/UC e TR/Casos de uso e requisitos obrigatórios.md](<docs/UC e TR/Casos de uso e requisitos obrigatórios.md>): atores, casos de uso (UC), requisitos funcionais (RF), regras de negócio (RN), requisitos não funcionais (RNF), arquivo de limites e o que fica fora do MVP. Ele é a fonte da verdade do **que** o sistema faz; os documentos de arquitetura dizem **como**.

Antes de implementar ou alterar uma funcionalidade:

1. Leia o caso de uso e os requisitos ligados a ela no documento, incluindo os fluxos alternativos.
2. Implemente o que está ali: fluxo principal, fluxos alternativos e regras de negócio que se aplicam. Cite os IDs (`UC-18`, `RF-29`, `RN-04`...) no registro de `docs/` do commit.
3. Priorize os itens **Obrigatório**. Só faça **Desejável** ou **Futuro** se for pedido.
4. Não crie funcionalidade que o documento põe fora do MVP ou nas limitações (correção e nota, OCR, cadastro aberto, integração com Moodle etc.) sem perguntar antes.

Regras que valem em todo código:

- As regras de negócio (RN-01 a RN-21) não podem ser desligadas por configuração. Em especial: isolamento entre escolas (RN-01), resposta só com material da própria disciplina (RN-04), fonte em toda resposta e nada de fonte inventada (RN-05) e painel do professor sem identificar o aluno (RN-08).
- Todo limite numérico (tamanho de upload, mensagens por dia, tentativas, prazos, retenção) fica em `backend/app/config/limits.py`, com padrão e variável de ambiente (RNF-16). Nenhum limite fixo no código fora dele.
- Interface e respostas do tutor em português do Brasil (RNF-15).
- Requisitos não funcionais com "como medir" automatizável (isolamento, limite de login, latência, custo) ganham teste ou registro junto com a funcionalidade.

Se o pedido contradiz o documento ou ele não cobre o caso, pergunte antes. Se a decisão mudar o escopo, atualize o documento no mesmo commit.

## Arquitetura (obrigatória)

Todo código novo segue a estrutura documentada. Leia o documento antes de criar arquivos:

- **Backend:** [docs/arquitetura/backend.md](docs/arquitetura/backend.md). Cada domínio é um módulo em `backend/app/modules/<modulo>/` com `controller.py`, `service.py`, `repository.py`, `schemas.py`, `policies.py` e `models.py`. Código compartilhado em `core/`, configurações em `config/`, banco em `database/`.
- **Frontend:** [docs/arquitetura/frontend.md](docs/arquitetura/frontend.md). Mesma organização do front do LineFlow: `src/componentes/`, `src/hooks/`, `src/store/`, `src/tipos/`, `src/lib/api/`, com nomes em português e arquivos em kebab-case.

- **Sistema:** [docs/arquitetura/multi-escola.md](docs/arquitetura/multi-escola.md). Multi-escola com RLS, load balancer, worker, Redis e storage S3, e a ordem de implementação por fases.

Regras de multi-escola que não podem ser quebradas:

- Rota com dados de escola sempre depende de `require("acao")` ou `get_tenant`.
- Tabela nova com dados de escola tem `escola_id`, entra no RLS na migration e ganha uma rota em `ROTAS_POR_ESCOLA` no `backend/tests/test_isolamento.py`.
- `get_admin_db` (ignora o RLS) só em rotas de superadmin.

Se uma mudança precisar fugir dessa estrutura, pergunte antes e, se aprovada, atualize o documento de arquitetura no mesmo commit.

## Ambiente local

- `docker compose -f infra/docker-compose.yml up -d --build` sobe tudo (API em `localhost:8001`, Postgres em `localhost:5433`).
- Testes: `cd backend && .venv\Scripts\python -m pytest` com o Postgres do Docker rodando.
- No Windows, código async que acessa o banco fora do uvicorn precisa de `asyncio.run(..., loop_factory=asyncio.SelectorEventLoop)`.

## Registro de evolução em `docs/`

Todo commit feito pelo Claude deve ser documentado na pasta `docs/`, organizado por dia.

### Estrutura

```
docs/
├── 2026-12-02/
│   ├── 01-estrutura-inicial.md
│   └── 02-script-dev-na-raiz.md
└── 2026-12-03/
    └── 01-modelagem-do-banco.md
```

- **Uma pasta por dia** com commits, nomeada `AAAA-MM-DD` (data local do commit). Se a pasta do dia já existir, use-a.
- **Um arquivo por commit**, nomeado `NN-descricao-curta.md`:
  - `NN` é a sequência do commit no dia (`01`, `02`, ...), seguindo o maior número já existente na pasta.
  - `descricao-curta` em kebab-case, sem acentos, com poucas palavras.

### Conteúdo de cada arquivo

Simples e direto, em português:

```markdown
# <Título do commit>

**Mensagem do commit:** `<primeira linha da mensagem do commit>`

## O que mudou
- <mudança 1, em uma linha>
- <mudança 2>

## Por quê
<1 a 3 frases sobre o motivo da mudança.>

## Arquivos principais
- `caminho/do/arquivo`
```

### Fluxo ao commitar

1. Revise o que vai entrar no commit (`git status` / `git diff`).
2. Crie o arquivo de registro em `docs/<data>/` seguindo o modelo acima.
3. Inclua o arquivo de registro **no mesmo commit** das mudanças que ele descreve.
4. Não inclua o hash do commit no arquivo (ele não existe antes do commit). O histórico do git liga o registro ao commit.

Commits que só corrigem um registro de `docs/` não precisam de um registro próprio.

## Front-end e Design System (OBRIGATÓRIO)

Antes de criar qualquer página, componente ou alterar qualquer elemento visual (layout, cor, fonte, espaçamento, ícone, gráfico, estado de hover/foco, tema), siga estas fontes:

@docs/design/DESIGN.md

- Identidade visual (fonte da verdade de marca): `docs/identidade-visual/` — logos, símbolo ✦ e paleta aivo. Fonte de títulos: Jost (substitui a Montreal Serial).
- Referência de layout: `docs/design/reference.png` — abra a imagem antes de criar ou reestruturar uma tela. Use só estrutura, espaçamento, formas e hierarquia; NUNCA as cores dela.
- Style guide vivo: rota `/design`. Todo componente novo ou alterado deve aparecer lá.
- Como construir componentes e ícones (organização, peso, ícones próprios, mobile e paisagem): `docs/design/COMPONENTES.md`. Ícone só do `componentes/ui/icones.ts`, um por conceito.

### Regras
1. Use apenas os tokens semânticos do DESIGN.md (`bg-card`, `text-ink`, `bg-primary`, `bg-accent`, `chart-1`…). Nenhum hex, rgb ou cor padrão do Tailwind (`blue-500`, `gray-100` etc.) solto em componentes.
2. Reutilize os componentes de `frontend/src/componentes/ui/` e de `frontend/src/componentes/<feature>/` (ex.: `dashboard/`, `chat/`) antes de criar novos. Se precisar de um componente novo, siga os padrões da seção 7 do DESIGN.md e adicione-o à rota `/design`.
3. Lime só como fundo, com texto Deep Plum. Lavender nunca como texto em fundo claro. Um acento forte por card.
4. Toda tela precisa funcionar no tema claro (padrão) e no escuro, com contraste AA e foco visível.
5. Títulos e números em Jost Bold (`font-display`), números com `tabular-nums`.
6. Responsivo: o IconRail vira bottom bar e os cards empilham no mobile.

### Antes de dar uma tarefa de front como concluída
- Passe pelo checklist da seção 10 do DESIGN.md.
- Rode o projeto e confira a tela nos dois temas.
- Se algo exigir fugir do DESIGN.md, pare e pergunte antes. Se a regra mudar, atualize o DESIGN.md no mesmo commit.
