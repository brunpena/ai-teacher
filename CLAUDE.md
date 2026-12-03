# CLAUDE.md

Instruções para o Claude neste repositório.

## Projeto

Professor IA: tutor de IA baseado no material do professor (RAG). Visão geral, stack e arquitetura estão no [README.md](README.md).

- `backend/`: FastAPI (Python), ambiente virtual em `backend/.venv`
- `frontend/`: SvelteKit + TypeScript
- `npm run dev` na raiz sobe os dois juntos (via `concurrently`)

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
