import { error } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';
import type { DisciplinaDetalhe } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-18: a disciplina do aluno (nome, tutor, liberado, arquivada). As conversas carregam no navegador.
export const load: PageServerLoad = async (event) => {
	const resposta = await chamarApi(event, `/disciplinas/${event.params.id}`);
	if (resposta.status === 404 || resposta.status === 403 || resposta.status === 422) {
		error(404, 'Disciplina não encontrada ou você não está matriculado nela.');
	}
	if (!resposta.ok) error(resposta.status, 'Não foi possível abrir a disciplina. Tente de novo.');
	return { disciplina: (await resposta.json()) as DisciplinaDetalhe };
};
