import type { Cookies } from '@sveltejs/kit';
import type { Papel, Sessao } from '#tipos/sessao.ts';

/** Cookie do access token (docs/arquitetura/multi-escola.md, seção Login). */
export const COOKIE_ACCESS = 'aivo_access';

const PAPEIS: readonly Papel[] = ['admin', 'professor', 'aluno'];

/**
 * Lê a sessão do cookie `aivo_access` SEM verificar a assinatura: o front não tem o segredo
 * do JWT. Serve só para escolher a navegação; a API confere o token em toda chamada.
 * Token ausente, malformado ou vencido conta como sem sessão (o refresh entra na fase de auth).
 */
export function lerSessao(cookies: Cookies): Sessao | null {
	const token = cookies.get(COOKIE_ACCESS);
	if (!token) return null;

	try {
		const parte = token.split('.')[1];
		if (!parte) return null;
		const base64 = parte.replace(/-/g, '+').replace(/_/g, '/');
		const payload = JSON.parse(
			atob(base64.padEnd(Math.ceil(base64.length / 4) * 4, '='))
		) as Partial<Record<'sub' | 'papel' | 'exp' | 'sa', unknown>>;

		if (typeof payload.sub !== 'string') return null;
		if (typeof payload.exp === 'number' && payload.exp * 1000 <= Date.now()) return null;

		const papel = PAPEIS.find((p) => p === payload.papel) ?? null;
		return { usuarioId: payload.sub, papel, isSuperadmin: payload.sa === true };
	} catch {
		return null;
	}
}
