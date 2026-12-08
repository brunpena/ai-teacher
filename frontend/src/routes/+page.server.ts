import { redirect } from '@sveltejs/kit';
import { lerSessao } from '#lib/server/sessao.ts';
import type { Papel } from '#tipos/sessao.ts';
import type { PageServerLoad } from './$types';

/** Página inicial de cada papel. */
const INICIO_POR_PAPEL: Record<Papel, string> = {
	aluno: '/minhas-disciplinas',
	professor: '/disciplinas',
	admin: '/painel'
};

// A home não tem tela própria: manda cada usuário para o início da área dele.
export const load: PageServerLoad = ({ cookies }) => {
	const sessao = lerSessao(cookies);
	if (!sessao?.papel) redirect(303, '/login');
	redirect(303, INICIO_POR_PAPEL[sessao.papel]);
};
