import type { RequestHandler } from './$types';
import { chamarApi } from '#lib/server/api.ts';

/**
 * Proxy genérico: o navegador chama /api/<caminho> no próprio domínio do
 * front, e esta rota repassa para <API_URL>/<caminho> no FastAPI.
 *
 * O corpo da resposta é devolvido como stream (sem esperar o fim), então o
 * SSE do chat chega ao navegador enquanto o modelo ainda escreve.
 */

// Tempo máximo da função na Vercel: precisa cobrir a resposta mais longa do chat
export const config = { maxDuration: 60 };

/** Headers da resposta do FastAPI que não devem ser repassados. */
const HEADERS_DESCARTADOS = new Set([
	'connection',
	'keep-alive',
	'transfer-encoding',
	'content-encoding', // o fetch do Node já descomprimiu o corpo
	'content-length'
]);

const repassar: RequestHandler = async (event) => {
	const { request, params, url } = event;
	const temCorpo = request.method !== 'GET' && request.method !== 'HEAD';

	const resposta = await chamarApi(event, `${params.caminho}${url.search}`, {
		method: request.method,
		// O corpo da requisição é sempre JSON pequeno (arquivos vão direto ao storage),
		// então vai inteiro, com Content-Length, em vez de em stream (chunked)
		body: temCorpo ? await request.arrayBuffer() : undefined,
		signal: request.signal
	});

	const headers = new Headers();
	resposta.headers.forEach((valor, nome) => {
		if (!HEADERS_DESCARTADOS.has(nome)) headers.set(nome, valor);
	});
	// Dados de um usuário: nada de cache compartilhado (proxy, CDN) nem cópia em disco.
	// O reaproveitamento fica no cache em memória da sessão (lib/cache-sessao.ts).
	if (!headers.has('cache-control')) headers.set('cache-control', 'private, no-store');

	return new Response(resposta.body, { status: resposta.status, headers });
};

export const GET = repassar;
export const POST = repassar;
export const PUT = repassar;
export const PATCH = repassar;
export const DELETE = repassar;
