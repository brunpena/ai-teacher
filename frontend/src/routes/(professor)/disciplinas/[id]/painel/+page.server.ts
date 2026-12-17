import { error } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';
import type { Painel } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-16 (RF-38, RF-39): painel agregado da disciplina. RN-08: a API não devolve dados do aluno.
// A disciplina (nome) vem do layout, carregada uma vez para todas as abas.
export const load: PageServerLoad = async (event) => {
	const dias = event.url.searchParams.get('dias');
	const query = dias && /^\d+$/.test(dias) ? `?dias=${dias}` : '';

	const painel = await chamarApi(event, `/disciplinas/${event.params.id}/painel${query}`);
	if (!painel.ok) error(painel.status, 'Não foi possível carregar o painel.');
	return { painel: (await painel.json()) as Painel };
};
