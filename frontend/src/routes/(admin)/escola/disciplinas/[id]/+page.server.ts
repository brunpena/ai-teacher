import { lerDaApi } from '#lib/server/dados.ts';
import type { DisciplinaDetalhe, Membro } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async (event) => {
	const [disciplina, membros] = await Promise.all([
		lerDaApi<DisciplinaDetalhe>(event, `/disciplinas/${event.params.id}`),
		lerDaApi<Membro[]>(event, '/escolas/membros?papel=professor&ativo=true')
	]);
	return { disciplina, professoresDaEscola: membros };
};
