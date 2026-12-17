import { error, type RequestEvent } from '@sveltejs/kit';
import { API_URL, INTERNAL_KEY } from '$app/env/private';
import { COOKIE_ACCESS } from '#lib/server/sessao.ts';
import type { ErroApi } from '#tipos/index.ts';

/** Headers da requisição original que seguem para o FastAPI. */
const HEADERS_REPASSADOS = ['accept', 'content-type', 'x-request-id'];

/**
 * Chamada do servidor do SvelteKit ao FastAPI. Único ponto que conhece a
 * `API_URL`: acrescenta a escola ativa, o access token do cookie, a chave
 * interna e o IP real do usuário (usado no rate limit).
 */
export async function chamarApi(
	event: RequestEvent,
	caminho: string,
	init: RequestInit = {}
): Promise<Response> {
	const headers = new Headers(init.headers);

	for (const nome of HEADERS_REPASSADOS) {
		const valor = event.request.headers.get(nome);
		if (valor && !headers.has(nome)) headers.set(nome, valor);
	}

	const accessToken = event.cookies.get(COOKIE_ACCESS);
	if (accessToken) headers.set('authorization', `Bearer ${accessToken}`);
	if (event.locals.escolaSlug) headers.set('x-escola-slug', event.locals.escolaSlug);
	if (INTERNAL_KEY) headers.set('x-internal-key', INTERNAL_KEY);
	headers.set('x-forwarded-for', event.getClientAddress());

	const url = `${API_URL}/${caminho.replace(/^\/+/, '')}`;
	return fetch(url, { ...init, headers });
}

// ---------- Leitura de respostas (um único lugar para o formato de erro da API) ----------

const MSG_ERRO = 'Algo deu errado. Tente de novo em instantes.';

/** Falha de rede: o FastAPI não respondeu. */
export const ERRO_CONEXAO: ErroApi = {
	code: 'SEM_CONEXAO',
	message: 'Não foi possível conectar ao servidor. Tente de novo em instantes.'
};

export interface OpcoesErro {
	/** Mensagem quando a API não mandou uma (corpo sem JSON, erro do proxy). */
	padrao?: string;
	/** Mensagem do 422 de validação do Pydantic, que não vem em português. */
	mensagem422?: string;
}

/**
 * Converte uma resposta de erro em `ErroApi`. Lê o `AppError` (`{ code, message }`) e o
 * `detail` em texto do FastAPI; o 422 do Pydantic (lista em inglês) vira `mensagem422`.
 */
export async function lerErro(
	resposta: Response,
	{ padrao = MSG_ERRO, mensagem422 = 'Confira os dados informados.' }: OpcoesErro = {}
): Promise<ErroApi> {
	try {
		const corpo = (await resposta.json()) as {
			code?: unknown;
			message?: unknown;
			detail?: unknown;
		};
		if (typeof corpo.message === 'string' && corpo.message) {
			return { code: typeof corpo.code === 'string' ? corpo.code : 'ERRO', message: corpo.message };
		}
		if (typeof corpo.detail === 'string' && corpo.detail) {
			return { code: 'ERRO', message: corpo.detail };
		}
	} catch {
		// corpo sem JSON: segue para as mensagens padrão
	}
	if (resposta.status === 422) return { code: 'DADOS_INVALIDOS', message: mensagem422 };
	return { code: 'ERRO', message: padrao };
}

export type Resultado<T> = { ok: true; dados: T } | { ok: false; erro: ErroApi; status: number };

export interface OpcoesPedido extends OpcoesErro {
	metodo?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';
	/** Vai como JSON. Tokens e senhas vão sempre no corpo, nunca na URL da API. */
	corpo?: unknown;
}

/**
 * Chamada do servidor que não derruba a página: devolve `{ ok, dados }` ou `{ ok: false,
 * erro, status }`. Sem conexão vira `ERRO_CONEXAO` com status 503.
 */
export async function pedirApi<T>(
	event: RequestEvent,
	caminho: string,
	{ metodo, corpo, ...opcoesErro }: OpcoesPedido = {}
): Promise<Resultado<T>> {
	const headers: Record<string, string> = { accept: 'application/json' };
	if (corpo !== undefined) headers['content-type'] = 'application/json';

	let resposta: Response;
	try {
		resposta = await chamarApi(event, caminho, {
			method: metodo ?? (corpo === undefined ? 'GET' : 'POST'),
			headers,
			body: corpo === undefined ? undefined : JSON.stringify(corpo)
		});
	} catch {
		return { ok: false, erro: ERRO_CONEXAO, status: 503 };
	}
	if (!resposta.ok) {
		return { ok: false, erro: await lerErro(resposta, opcoesErro), status: resposta.status };
	}
	const texto = await resposta.text();
	return { ok: true, dados: (texto ? JSON.parse(texto) : undefined) as T };
}

export interface OpcoesLeitura {
	/** Mensagem da página de erro quando a API não mandou uma. */
	padrao?: string;
	/**
	 * Com ela, 403, 404 e 422 (id inválido) viram 404 com esta mensagem: a página não diz
	 * se o recurso existe em outra escola ou disciplina (RN-01).
	 */
	naoEncontrado?: string;
}

/** GET para a carga inicial de uma página (`+page.server.ts`). Falha vira a página de erro. */
export async function lerDaApi<T>(
	event: RequestEvent,
	caminho: string,
	{ padrao = 'Não foi possível carregar esta página.', naoEncontrado }: OpcoesLeitura = {}
): Promise<T> {
	const resultado = await pedirApi<T>(event, caminho, { padrao });
	if (resultado.ok) return resultado.dados;
	if (naoEncontrado && [403, 404, 422].includes(resultado.status)) error(404, naoEncontrado);
	error(resultado.status, resultado.erro.message);
}
