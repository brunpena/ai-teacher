import { redirect, type RequestEvent } from '@sveltejs/kit';
import { inicioDaSessao } from '#lib/navegacao.ts';
import type { Papel, Sessao } from '#tipos/sessao.ts';

/**
 * Guarda das áreas `(aluno)`, `(professor)`, `(admin)` e `(superadmin)`, usada
 * no `+layout.server.ts` de cada uma. Só decide a navegação: quem protege os
 * dados é a API, que confere o token e o papel em toda chamada.
 */

function paraLogin(event: Pick<RequestEvent, 'url'>): never {
	const voltar = event.url.pathname + event.url.search;
	redirect(303, `/login?voltar=${encodeURIComponent(voltar)}`);
}

/** Exige sessão de qualquer papel (ex.: a conta do usuário). Sem sessão vai para o login. */
export function exigirSessao(event: Pick<RequestEvent, 'url' | 'locals'>): Sessao {
	const sessao = event.locals.sessao;
	if (!sessao) paraLogin(event);
	return sessao;
}

/** Exige sessão com um dos papéis; quem tem outro papel vai para o início da própria área. */
export function exigirPapel(
	event: Pick<RequestEvent, 'url' | 'locals'>,
	papeis: readonly Papel[]
): Sessao {
	const sessao = event.locals.sessao;
	if (!sessao) paraLogin(event);
	if (!sessao.papel || !papeis.includes(sessao.papel)) redirect(303, inicioDaSessao(sessao));
	return sessao;
}

export function exigirSuperadmin(event: Pick<RequestEvent, 'url' | 'locals'>): Sessao {
	const sessao = event.locals.sessao;
	if (!sessao) paraLogin(event);
	if (!sessao.isSuperadmin) redirect(303, inicioDaSessao(sessao));
	return sessao;
}
