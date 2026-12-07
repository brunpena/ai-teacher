import type { RequestEvent } from '@sveltejs/kit';
import { API_URL, INTERNAL_KEY } from '$app/env/private';

/** Cookies httpOnly com os tokens da API (gravados pelo SvelteKit no login). */
export const COOKIE_ACCESS = 'aivo_access';
export const COOKIE_REFRESH = 'aivo_refresh';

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
