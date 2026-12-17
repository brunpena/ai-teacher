# Arquitetura do frontend

Estrutura **obrigatória** do frontend (SvelteKit + TypeScript). Segue a mesma organização do front do **LineFlow** (`lineFlow-mpdevelop-next-pwa`): pastas em português, separadas por tipo (`componentes`, `hooks`, `store`, `tipos`, `lib/api`), com o que é do Next.js trocado pelo equivalente do SvelteKit. O desenho do sistema (escola por subdomínio, BFF, proxy) está em [multi-escola.md](multi-escola.md).

## Estrutura

```
frontend/src/
├── routes/                       # Páginas e rotas de servidor (equivale a src/app do Next)
│   ├── +layout.svelte
│   ├── +page.svelte
│   ├── (auth)/                   # login, cadastro, recuperar senha, aceitar convite
│   ├── (aluno)/                  # minhas disciplinas, chat, listas e materiais com o aivo ao lado
│   ├── (professor)/              # disciplinas, acervo (tutor, listas, acompanhamento, provas antigas), tutor
│   ├── (admin)/                  # membros, disciplinas, estatísticas da escola
│   ├── (superadmin)/             # painel global em admin.aivo.app (escolas, planos)
│   └── api/[...caminho]/+server.ts   # Proxy genérico: navegador ──▶ SvelteKit ──▶ FastAPI (inclui SSE)
├── componentes/
│   ├── ui/                       # Base reutilizável: botao.svelte, campo.svelte, modal.svelte + index.ts
│   └── <feature>/                # Por funcionalidade: auth/, chat/, disciplinas/, materiais/
├── hooks/                        # Lógica reativa reaproveitável: use-*.svelte.ts
├── store/                        # Estado global de UI: store-*.svelte.ts
├── tipos/                        # Tipos de domínio: usuario.ts, disciplina.ts + index.ts
├── lib/
│   ├── api/                      # Conectores, um por módulo do backend: auth.ts, disciplinas.ts + index.ts
│   ├── api-client.ts             # fetch para /api (mesmo domínio), erros em ErroApi, mensagemDoErro()
│   ├── escola.ts                 # Escola a partir do host (subdomínio)
│   ├── server/                   # Só roda no servidor
│   │   └── api.ts                # chamarApi, pedirApi, lerDaApi e lerErro: toda chamada ao FastAPI
│   ├── assets/                   # Imagens e SVGs importados pelo código
│   ├── styles/                   # tokens.css (Tailwind v4 + tokens do docs/design/DESIGN.md)
│   └── <utilitario>.ts           # formatadores.ts (todo número e data da tela), periodos.ts...
├── hooks.server.ts               # Escola pelo subdomínio (locals.escolaSlug), sessão e refresh
├── env.ts                        # Variáveis de ambiente (API_URL, INTERNAL_KEY, DOMINIO_BASE, ESCOLA_PADRAO)
├── service-worker/               # PWA
├── app.html
└── app.d.ts
```

> `src/hooks/` (pasta, composables do app) e `src/hooks.server.ts` (arquivo especial do SvelteKit) são coisas diferentes, apesar do nome.

Os grupos `(auth)`, `(aluno)`, `(professor)` e `(admin)` não aparecem na URL; servem para cada área ter o próprio `+layout` (menu, checagem de papel). A página do professor fica em `/disciplinas/...` e não em `/professor/disciplinas/...`.

## Equivalência com o LineFlow

| LineFlow (Next.js) | Aqui (SvelteKit) |
|---|---|
| `src/app/` | `src/routes/` |
| `src/componentes/ui`, `src/componentes/<feature>` | igual |
| `src/hooks/use-*.ts` (React + TanStack Query) | `src/hooks/use-*.svelte.ts` (runes `$state`, `$derived`) |
| `src/store/use-store-*.ts` (Zustand) | `src/store/store-*.svelte.ts` (classe com `$state`) |
| `src/tipos/` | igual |
| `src/lib/api/<modulo>.ts` + `src/lib/api-client.ts` | igual |
| `src/lib/server/` | igual (o SvelteKit impede importar no navegador) |
| `src/providers/` (contextos React) | Sem pasta própria: contexto via `setContext` no `+layout.svelte`, com a função de criar/ler o contexto em `hooks/` |
| `src/proxy.ts` (middleware) | `src/hooks.server.ts` |
| `process.env.NEXT_PUBLIC_*` | `src/env.ts` (`defineEnvVars`), lido com `import { API_URL } from '$app/env/private'` |
| Aliases `@componentes/*`, `@hooks/*`, `@store/*`, `@tipos/*`, `@lib/*` | `#componentes/*`, `#hooks/*`, `#store/*`, `#tipos/*`, `#lib/*` (em `package.json` → `imports`) |

## Fluxo de dados

```
componente / página
      │
      ├── leitura ao abrir a página ──▶ +page.server.ts (load) ──▶ lib/server/api.ts ──▶ FastAPI
      │
      └── interação no cliente ──▶ hooks/use-*.svelte.ts ──▶ lib/api/<modulo>.ts ──▶ lib/api-client.ts
                                                                                         │
                                                                     /api/... (proxy) ◀──┘ ──▶ FastAPI
```

- O **navegador nunca fala direto com o FastAPI**. Tudo passa pelo SvelteKit, que mantém os cookies de sessão no domínio do front (ver README, seção Autenticação).
- Componente **não chama `fetch`**: usa um hook ou um conector de `lib/api/`.
- `API_URL` e segredos só existem em `lib/server/` e em arquivos `*.server.ts`.

## Responsabilidade de cada pasta

| Pasta | Faz | Não faz |
|---|---|---|
| `routes/` | Monta a página com componentes, carrega dados (`+page.server.ts`), define layouts | Regras de negócio grandes, componentes reutilizáveis |
| `componentes/ui/` | Peças visuais genéricas, sem saber de domínio (botão, campo, card, modal) | Chamar API |
| `componentes/<feature>/` | Componentes de uma funcionalidade (ex.: `chat/caixa-mensagem.svelte`) | Acessar `lib/server` |
| `hooks/` | Estado + efeitos reaproveitáveis (ex.: `use-chat.svelte.ts` cuidando do streaming). Ações de tela (salvar, desativar, reenviar) passam por `useAcao` (`use-acao.svelte.ts`): estado de ocupado, toast de sucesso e erro num lugar só | Markup |
| `store/` | Estado global de UI compartilhado entre telas (toast, sidebar, tema) | Dados do servidor que pertencem a uma página |
| `tipos/` | Interfaces e tipos de domínio, espelhando os schemas `*Out` do backend | Lógica |
| `lib/api/` | Uma função por endpoint do módulo, tipada com `tipos/` | Estado, UI |
| `lib/` (raiz) | Utilitários puros: formatadores, constantes, validações | Componentes |

## Peças compartilhadas (use antes de escrever de novo)

| Precisa de | Use |
|---|---|
| Número, data, tamanho, plural ("3 membros", `formatarContagem`), resumo "código · período" | `lib/formatadores.ts` |
| Mensagem de erro da API para a tela | `mensagemDoErro` (`lib/api-client.ts`) |
| Ação de tela com "ocupado", toast de sucesso e de erro | `useAcao` (`hooks/use-acao.svelte.ts`) |
| Rótulo + controle + dica + erro de formulário | `MolduraCampo` (já usada por `Campo`, `Selecao`, `AreaTexto`, `CaixaMarcacao`) |
| Linha de erro curta (ícone `danger` + texto) | `MensagemErro` |
| Ícone em quadrado tintado | `TileIcone` (`tom`: neutro, primary, lavender, accent) |
| Título de card com subtítulo e ações | `CabecalhoCard` |
| Card inteiro clicável | `CardLink` |
| Lista em card | `ListCard` + `LinhaLista` (com `fim` e `abaixo`) |
| Lista de gestão com filtro, vazio e contagem | `ListaFiltrada` |
| Abas ou filtro em pílula | `Abas` (com `href`: navegação; sem: botões com `onselecionar`) |
| Modal com "Cancelar" + ação | `Modal` com `acao={{ rotulo, onclick ou form, carregando, variante }}` |
| Confirmar ação que apaga, remove ou desativa | `ModalConfirmacao` |
| Gaveta lateral (navegação, conversas) | `Gaveta` |

## Convenções

1. **Nomes em português, arquivos em kebab-case**: `caixa-mensagem.svelte`, `use-disciplinas.svelte.ts`, `formatadores.ts`. O componente é importado em PascalCase: `import CaixaMensagem from '#componentes/chat/caixa-mensagem.svelte'`.
2. **Barrel `index.ts`** em `componentes/ui`, `tipos` e `lib/api`, para importar de um lugar só: `import { Botao } from '#componentes/ui/index.ts'`.
3. **Imports com `#` levam a extensão do arquivo** (`'#lib/escola.ts'`, `'#tipos/disciplina.ts'`): no SvelteKit 3 os aliases vêm do campo `imports` do `package.json`, que não adivinha extensões.
4. **Hooks começam com `use-`** e terminam em `.svelte.ts` (necessário para usar runes fora de componentes).
5. **Stores começam com `store-`** e exportam uma instância única.
6. **Conector por módulo do backend**: `lib/api/disciplinas.ts` corresponde a `backend/app/modules/disciplinas`. Nomes de campos seguem o que a API devolve.
7. **Cores e fontes só pelos tokens** do [DESIGN.md](../design/DESIGN.md), definidos em `lib/styles/tokens.css` e usados como classes do Tailwind v4 (`bg-card`, `text-ink`, `bg-primary`). Nada de hex nem cores padrão do Tailwind. Tema escuro pela classe `.dark` (`store/store-tema.svelte.ts`). Componente novo entra na rota `/design`.
8. Uma página nova em `routes/` usa componentes de `componentes/`; se um trecho da página passar de ~50 linhas ou for usado em dois lugares, vira componente.

## Exemplos

### Tipo (`tipos/disciplina.ts`)

```ts
export interface Disciplina {
	id: string;
	nome: string;
	codigo: string | null;
	periodo: string | null;
	arquivada: boolean;
}
```

### Conector (`lib/api/disciplinas.ts`)

```ts
import { api } from '#lib/api-client.ts';
import type { Disciplina } from '#tipos/disciplina.ts';

// Caminhos relativos ao proxy: api.get('/disciplinas') chama /api/disciplinas
export const disciplinasApi = {
	listar: () => api.get<Disciplina[]>('/disciplinas'),
	obter: (id: string) => api.get<Disciplina>(`/disciplinas/${id}`)
};
```

### Hook (`hooks/use-disciplinas.svelte.ts`)

O hook é uma classe com campos `$state`/`$derived` (como os stores), devolvida por uma função `useX`. Os métodos são arrow functions, para continuarem funcionando quando passados como callback (`onclick={d.arquivar}`). Ações que avisam por toast passam por `useAcao` (`hooks/use-acao.svelte.ts`), que também guarda qual ação está em andamento; mensagens de erro por `mensagemDoErro` (`lib/api-client.ts`).

```ts
import { disciplinasApi } from '#lib/api/disciplinas.ts';
import type { Disciplina } from '#tipos/disciplina.ts';
import { useAcao } from './use-acao.svelte.ts';

class Disciplinas {
	itens = $state<Disciplina[]>([]);
	private acao = useAcao();

	constructor(inicial: Disciplina[]) {
		this.itens = inicial;
	}

	/** Id da linha com ação em andamento: o botão dela mostra o carregando. */
	get ocupado() {
		return this.acao.ocupado;
	}

	arquivar = async (id: string) => {
		const r = await this.acao.executar(id, () => disciplinasApi.arquivar(id), {
			sucesso: 'Disciplina arquivada.'
		});
		if (r.ok) this.itens = this.itens.map((d) => (d.id === id ? r.valor : d));
	};
}

export const useDisciplinas = (inicial: () => Disciplina[]) => new Disciplinas(inicial());
```

### Store (`store/store-toast.svelte.ts`)

```ts
type Toast = { id: number; tipo: 'sucesso' | 'erro'; mensagem: string };

class StoreToast {
	itens = $state<Toast[]>([]);

	mostrar(tipo: Toast['tipo'], mensagem: string) {
		const id = Date.now();
		this.itens.push({ id, tipo, mensagem });
		setTimeout(() => this.fechar(id), 4000);
	}

	fechar(id: number) {
		this.itens = this.itens.filter((t) => t.id !== id);
	}
}

export const storeToast = new StoreToast();
```

## Leitura no servidor (`+page.server.ts`)

```ts
import { lerDaApi, pedirApi } from '#lib/server/api.ts';
import type { DisciplinaDetalhe, Tutor } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async (event) => {
	// Sem ela a página não abre: falha vira a página de erro com a mensagem da API
	const disciplina = await lerDaApi<DisciplinaDetalhe>(event, `/disciplinas/${event.params.id}`, {
		naoEncontrado: 'Disciplina não encontrada.' // 403, 404 e 422 viram 404 (RN-01)
	});
	// Opcional: o resultado diz se deu certo, sem derrubar a página
	const tutor = await pedirApi<Tutor>(event, `/disciplinas/${disciplina.id}/tutor`);
	return { disciplina, tutor: tutor.ok ? tutor.dados : null };
};
```

Tudo passa por `lib/server/api.ts`:

- `chamarApi`: o `fetch` cru, que envia a escola do subdomínio, o access token do cookie, a chave interna e o IP do usuário. Só para casos especiais (proxy `/api`, refresh).
- `pedirApi<T>`: devolve `{ ok: true, dados }` ou `{ ok: false, erro, status }` (sem conexão: `SEM_CONEXAO`, 503). Use em form actions e em dados opcionais.
- `lerDaApi<T>`: GET de carga de página; falha vira `error()`.
- `lerErro`: o único lugar que lê o formato de erro da API (`{ code, message }`, `detail`, 422 do Pydantic).

No navegador, o equivalente é `mensagemDoErro(e, padrao?)` de `lib/api-client.ts`: devolve a mensagem do `ErroApi` ou o texto padrão, nunca a mensagem técnica de outro erro.

## Formatação de número e data

Toda formatação para a tela vem de `lib/formatadores.ts` (RNF-15); não crie `Intl` nem `toLocale*` em componente. Funções sem sufixo recebem data ISO com hora e usam o fuso do navegador (`formatarData` → 14/12/2026, `formatarDiaMes` → 14/12, `formatarDataAbreviada`, `formatarDataHoraAbreviada`, `formatarDataHoraPorExtenso`). As terminadas em `DoDia` recebem `AAAA-MM-DD` e não passam pelo fuso (`formatarDataDoDia`, `formatarDiaMesDoDia`). Também ficam lá `formatarNumero`, `formatarPercentual` e `formatarTamanho`.

## Chamadas ao back e cache da sessão

Regras para a tela chamar a API só quando precisa e sem expor dados do usuário:

- **Login persistente só pelo refresh token**, no cookie httpOnly `aivo_refresh` (RNF-01). Ele evita o login a cada visita; o `hooks.server.ts` renova o access token sozinho. Nenhum dado do usuário vai para localStorage, sessionStorage ou IndexedDB.
- **Cache de leituras em memória** (`lib/cache-sessao.ts`): `lerComCache(chave, buscar)` busca uma vez e reaproveita; chamadas iguais em paralelo esperam a mesma busca. Quem muda o dado grava o valor novo com `gravarCache` (ou `invalidarCache`). Só no navegador: no servidor o módulo é compartilhado entre usuários e não guarda nada. As chaves ficam em `chavesCache`.
- **O cache é de um usuário só**: o AppShell chama `vincularUsuario` e o formulário de sair chama `limparCache`. Recarregar a página também zera tudo.
- **Dado comum a várias abas vai no layout** (`+layout.server.ts`), que o SvelteKit só roda de novo quando o parâmetro muda. Ex.: `/disciplinas/[id]` carrega a disciplina uma vez para todas as abas do professor.
- **Lista que várias abas filtram** usa load universal (`+page.ts`) com o cache. Ex.: o acervo (`lib/acervo.ts`), que as abas de material, listas, acompanhamento e provas reaproveitam.
- **Depois de criar, alterar ou remover, use a resposta da API** para atualizar a lista na tela, sem buscar a lista inteira de novo.
- **Nada de N+1**: se a tela precisa de um dado por item, a API devolve junto na lista (ex.: `GET /disciplinas?com_professores=true`).
- **Contagem não baixa lista**: a visão geral usa endpoint de contagem (`GET /escolas/resumo`), sem nomes nem e-mails.
- Respostas com dados de quem está logado (proxy `/api` e páginas) saem com `cache-control: private, no-store`.

## O que já existe e o que falta

- **Pronto:** `hooks.server.ts` (escola pelo subdomínio e renovação da sessão), `env.ts`, `lib/escola.ts`, `lib/server/api.ts`, o proxy `routes/api/[...caminho]/+server.ts`, `store/store-tema.svelte.ts` e a rota `/design`.
- **Sessão:** o login (`routes/(auth)/login`) usa uma form action que chama `lib/server/auth.ts`; os tokens ficam nos cookies httpOnly `aivo_access` e `aivo_refresh` (`lib/server/sessao.ts`). O `hooks.server.ts` renova o access token quando ele vence e guarda em `locals.sessao` o que o token diz (papel, superadmin), sem verificar a assinatura: quem protege os dados é a API. Requisições paralelas com o mesmo refresh token reaproveitam uma única renovação. `POST /sair` encerra a sessão.
- **Áreas por papel (RF-06):** cada grupo tem um `+layout.server.ts` com `exigirPapel` ou `exigirSuperadmin` (`lib/server/acesso.ts`). Sem sessão vai para `/login?voltar=...`; com outro papel, para o início da própria área (`lib/navegacao.ts`). As páginas internas ainda são placeholders.
- **Conectores prontos:** `lib/api-client.ts` (cliente do navegador para `/api`, com `ErroApi`), `lib/api/` (um conector por módulo do backend) e `tipos/` (um arquivo por módulo).
- **A criar quando a primeira funcionalidade precisar:** o conteúdo das áreas e `hooks/`.

Para testar escolas diferentes no dev, acesse `http://utfpr.localhost:5173` ou `http://ifpr.localhost:5173` (o navegador resolve `*.localhost` sozinho). Em `http://localhost:5173` vale `ESCOLA_PADRAO`.
