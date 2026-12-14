import { error } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';
import type { DisciplinaDetalhe, Painel } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-16 (RF-38, RF-39): painel agregado da disciplina. RN-08: a API não devolve dados do aluno.
export const load: PageServerLoad = async (event) => {
	const { id } = event.params;
	const dias = event.url.searchParams.get('dias');
	const query = dias && /^\d+$/.test(dias) ? `?dias=${dias}` : '';

	const [painel, disciplina] = await Promise.all([
		chamarApi(event, `/disciplinas/${id}/painel${query}`),
		chamarApi(event, `/disciplinas/${id}`)
	]);
	if (!painel.ok) error(painel.status, 'Não foi possível carregar o painel.');
	if (!disciplina.ok) error(disciplina.status, 'Não foi possível carregar a disciplina.');

	return {
		painel: (await painel.json()) as Painel,
		disciplina: (await disciplina.json()) as DisciplinaDetalhe
	};
};
