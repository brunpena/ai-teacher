import type { Cookies, RequestEvent } from '@sveltejs/kit';
import type { Papel, Sessao, TokensApi } from '#tipos/index.ts';

/** Cookies httpOnly com os tokens da API (docs/arquitetura/multi-escola.md, seção Login). */
export const COOKIE_ACCESS = 'aivo_access';
export const COOKIE_REFRESH = 'aivo_refresh';

/** Renova o access token um pouco antes de vencer, para não expirar no meio da chamada à API. */
const MARGEM_RENOVACAO_MS = 10_000;

const PAPEIS: readonly Papel[] = ['admin', 'professor', 'aluno'];

interface Payload {
	sub?: unknown;
	papel?: unknown;
	exp?: unknown;
	sa?: unknown;
}

function lerPayload(token: string): Payload | null {
	try {
		const parte = token.split('.')[1];
		if (!parte) return null;
		const base64 = parte.replace(/-/g, '+').replace(/_/g, '/');
		return JSON.parse(atob(base64.padEnd(Math.ceil(base64.length / 4) * 4, '='))) as Payload;
	} catch {
		return null;
	}
}

/**
 * Lê a sessão do cookie `aivo_access` SEM verificar a assinatura: o front não tem o segredo
 * do JWT. Serve só para escolher a navegação; a API confere o token em toda chamada.
 * Token ausente, malformado ou perto de vencer conta como sem sessão (o hooks.server.ts renova).
 */
export function lerSessao(cookies: Cookies): Sessao | null {
	const token = cookies.get(COOKIE_ACCESS);
	const payload = token ? lerPayload(token) : null;
	if (!payload || typeof payload.sub !== 'string') return null;
	if (typeof payload.exp === 'number' && payload.exp * 1000 - MARGEM_RENOVACAO_MS <= Date.now()) {
		return null;
	}

	const papel = PAPEIS.find((p) => p === payload.papel) ?? null;
	return { usuarioId: payload.sub, papel, isSuperadmin: payload.sa === true };
}

/** Grava o par de tokens em cookies httpOnly, cada um com a própria validade. */
export function gravarTokens(event: RequestEvent, tokens: TokensApi): void {
	const base = {
		path: '/',
		httpOnly: true,
		sameSite: 'lax',
		// Em http://utfpr.localhost no dev o cookie não pode exigir HTTPS
		secure: event.url.protocol === 'https:'
	} as const;
	event.cookies.set(COOKIE_ACCESS, tokens.access_token, {
		...base,
		expires: new Date(tokens.access_expira_em)
	});
	event.cookies.set(COOKIE_REFRESH, tokens.refresh_token, {
		...base,
		expires: new Date(tokens.refresh_expira_em)
	});
}

export function limparTokens(cookies: Cookies): void {
	cookies.delete(COOKIE_ACCESS, { path: '/' });
	cookies.delete(COOKIE_REFRESH, { path: '/' });
}
