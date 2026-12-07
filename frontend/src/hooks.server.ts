import type { Handle } from '@sveltejs/kit/hooks';
import { DOMINIO_BASE, ESCOLA_PADRAO } from '$app/env/private';
import { escolaDoHost } from '#lib/escola.ts';

/**
 * Roda em toda requisição: descobre a escola pelo subdomínio e guarda em
 * `event.locals.escolaSlug`. O client do servidor (`#lib/server/api`) repassa
 * esse slug ao FastAPI no header `X-Escola-Slug`.
 *
 * - `utfpr.aivo.app` -> escola `utfpr`
 * - `admin.aivo.app` -> sem escola (painel global do superadmin)
 * - sem subdomínio (ex.: localhost:5173 no dev) -> `ESCOLA_PADRAO`, se definida
 *
 * Renovação do access token (refresh) entra aqui na fase de autenticação.
 */
export const handle: Handle = async ({ event, resolve }) => {
	const origem = escolaDoHost(event.url.host, DOMINIO_BASE);
	event.locals.escolaSlug =
		origem.tipo === 'escola'
			? origem.slug
			: origem.tipo === 'sem-subdominio'
				? (ESCOLA_PADRAO ?? null)
				: null;
	return resolve(event);
};
