import { redirect } from '@sveltejs/kit';
import { inicioDaSessao } from '#lib/navegacao.ts';
import type { PageServerLoad } from './$types';

// A home não tem tela própria: manda cada usuário para o início da área dele.
export const load: PageServerLoad = ({ locals }) => {
	redirect(303, inicioDaSessao(locals.sessao));
};
