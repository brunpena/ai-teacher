import { lerDaApi } from '#lib/server/api.ts';
import type { DisciplinaDetalhe, Painel } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-16 (RF-38, RF-39): painel agregado da disciplina. RN-08: a API não devolve dados do aluno.
export const load: PageServerLoad = async (event) => {
	const { id } = event.params;
	const dias = event.url.searchParams.get('dias');
	const query = dias && /^\d+$/.test(dias) ? `?dias=${dias}` : '';

	const [painel, disciplina] = await Promise.all([
		lerDaApi<Painel>(event, `/disciplinas/${id}/painel${query}`, {
			padrao: 'Não foi possível carregar o painel.'
		}),
		lerDaApi<DisciplinaDetalhe>(event, `/disciplinas/${id}`, {
			padrao: 'Não foi possível carregar a disciplina.'
		})
	]);
	return { painel, disciplina };
};
