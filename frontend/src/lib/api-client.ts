/**
 * Cliente HTTP do navegador. Fala só com `/api` (mesmo domínio): o proxy
 * `routes/api/[...caminho]` repassa ao FastAPI e os cookies de sessão
 * (httpOnly) seguem junto com `credentials: 'same-origin'`.
 *
 * Caminhos são relativos ao proxy: `api.get('/disciplinas')` chama `/api/disciplinas`.
 */

export type Query = Record<string, string | number | boolean | null | undefined>;

export const MENSAGEM_REDE =
	'Não foi possível falar com o servidor. Verifique sua conexão e tente de novo.';
const MENSAGEM_PADRAO = 'Algo deu errado. Tente de novo.';

/**
 * Erro de uma chamada à API. Lê o formato do backend:
 * - `AppError`: `{ code, message, ...extras }` (e `dados`, quando houver)
 * - FastAPI: `{ detail }`, string em HTTPException e lista de `{ msg }` na validação (422)
 *
 * `status` é 0 quando a rede falhou e nenhuma resposta chegou.
 */
export class ErroApi extends Error {
	readonly status: number;
	readonly mensagem: string;
	readonly codigo: string | undefined;
	readonly dados: unknown;

	constructor(status: number, mensagem: string, codigo?: string, dados?: unknown) {
		super(mensagem);
		this.name = 'ErroApi';
		this.status = status;
		this.mensagem = mensagem;
		this.codigo = codigo;
		this.dados = dados;
	}
}

/**
 * Mensagem para mostrar de um erro capturado. Só o `ErroApi` traz texto pronto para o
 * usuário; qualquer outro erro (bug, rede fora do `api`) vira `padrao`, para não vazar
 * mensagem técnica na tela.
 */
export function mensagemDoErro(erro: unknown, padrao = MENSAGEM_PADRAO): string {
	return erro instanceof ErroApi ? erro.mensagem : padrao;
}

function texto(valor: unknown): string | null {
	return typeof valor === 'string' && valor.trim() ? valor : null;
}

function mensagemDoDetail(detail: unknown): string | null {
	if (texto(detail)) return detail as string;
	if (Array.isArray(detail)) {
		const mensagens = detail
			.map((item) =>
				item && typeof item === 'object' ? texto((item as { msg?: unknown }).msg) : null
			)
			.filter((m): m is string => m !== null);
		if (mensagens.length) return mensagens.join('; ');
	}
	return null;
}

function lerJson(corpo: string): unknown {
	if (!corpo) return null;
	try {
		return JSON.parse(corpo);
	} catch {
		return null;
	}
}

/** Converte uma resposta de erro (status + corpo em texto) em `ErroApi`. Usado também pelo stream do chat. */
export function erroDaResposta(status: number, corpo: string): ErroApi {
	const json = lerJson(corpo);

	if (json && typeof json === 'object') {
		const registro = json as Record<string, unknown>;
		const codigo = texto(registro.code) ?? undefined;
		const mensagem =
			texto(registro.message) ?? mensagemDoDetail(registro.detail) ?? MENSAGEM_PADRAO;
		return new ErroApi(status, mensagem, codigo, registro.dados);
	}

	return new ErroApi(status, MENSAGEM_PADRAO);
}

function montarUrl(caminho: string, query?: Query): string {
	const base = `/api${caminho.startsWith('/') ? '' : '/'}${caminho}`;
	if (!query) return base;

	const partes = Object.entries(query)
		.filter(([, valor]) => valor !== undefined && valor !== null)
		.map(([chave, valor]) => `${encodeURIComponent(chave)}=${encodeURIComponent(String(valor))}`);

	return partes.length ? `${base}?${partes.join('&')}` : base;
}

async function requisitar<T>(metodo: string, url: string, corpo?: unknown): Promise<T> {
	const init: RequestInit = {
		method: metodo,
		credentials: 'same-origin',
		headers: { Accept: 'application/json' }
	};
	if (corpo !== undefined) {
		init.body = JSON.stringify(corpo);
		(init.headers as Record<string, string>)['Content-Type'] = 'application/json';
	}

	let resposta: Response;
	try {
		resposta = await fetch(url, init);
	} catch {
		throw new ErroApi(0, MENSAGEM_REDE);
	}

	// Sem corpo (204 ou vazio): nada a devolver
	if (resposta.status === 204) return undefined as T;

	const corpoTexto = await resposta.text().catch(() => '');

	if (!resposta.ok) throw erroDaResposta(resposta.status, corpoTexto);

	if (!corpoTexto) return undefined as T;
	return JSON.parse(corpoTexto) as T;
}

export const api = {
	get: <T>(caminho: string, query?: Query) => requisitar<T>('GET', montarUrl(caminho, query)),
	post: <T>(caminho: string, corpo?: unknown) => requisitar<T>('POST', montarUrl(caminho), corpo),
	put: <T>(caminho: string, corpo?: unknown) => requisitar<T>('PUT', montarUrl(caminho), corpo),
	patch: <T>(caminho: string, corpo?: unknown) => requisitar<T>('PATCH', montarUrl(caminho), corpo),
	delete: <T>(caminho: string) => requisitar<T>('DELETE', montarUrl(caminho))
};
