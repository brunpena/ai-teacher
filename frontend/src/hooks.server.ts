import type { Handle } from '@sveltejs/kit/hooks';
import { DOMINIO_BASE, ESCOLA_PADRAO } from '$app/env/private';
import { escolaDoHost } from '#lib/escola.ts';
import { renovarSessao } from '#lib/server/auth.ts';
import { COOKIE_REFRESH, lerSessao } from '#lib/server/sessao.ts';

/**
 * Roda em toda requisição:
 *
 * 1. Descobre a escola pelo subdomínio e guarda em `event.locals.escolaSlug`.
 *    O client do servidor (`#lib/server/api`) repassa esse slug ao FastAPI no
 *    header `X-Escola-Slug`.
 *    - `utfpr.aivo.app` -> escola `utfpr`
 *    - `admin.aivo.app` -> sem escola (painel global do superadmin)
 *    - sem subdomínio (ex.: localhost:5173 no dev) -> `ESCOLA_PADRAO`, se definida
 * 2. Se o access token venceu e há refresh token, renova a sessão (RF-03).
 * 3. Guarda em `event.locals.sessao` o que o access token diz (papel, superadmin),
 *    usado pelos layouts para escolher a área e o menu (RF-06).
 */
export const handle: Handle = async ({ event, resolve }) => {
	const origem = escolaDoHost(event.url.host, DOMINIO_BASE);
	event.locals.escolaSlug =
		origem.tipo === 'escola'
			? origem.slug
			: origem.tipo === 'sem-subdominio'
				? (ESCOLA_PADRAO ?? null)
				: null;

	let sessao = lerSessao(event.cookies);
	if (!sessao && event.cookies.get(COOKIE_REFRESH)) {
		await renovarSessao(event);
		sessao = lerSessao(event.cookies);
	}
	event.locals.sessao = sessao;

	return resolve(event);
};
