import { error } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';
import type { DisciplinaDetalhe, Tutor } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-15, RF-24: disciplina e tutor para a área de teste. As conversas carregam no navegador.
export const load: PageServerLoad = async (event) => {
	const id = event.params.id;
	const [respDisciplina, respTutor] = await Promise.all([
		chamarApi(event, `/disciplinas/${id}`),
		chamarApi(event, `/disciplinas/${id}/tutor`)
	]);
	if ([403, 404, 422].includes(respDisciplina.status)) {
		error(404, 'Disciplina não encontrada.');
	}
	if (!respDisciplina.ok) error(respDisciplina.status, 'Não foi possível abrir a disciplina.');

	return {
		disciplina: (await respDisciplina.json()) as DisciplinaDetalhe,
		// Sem tutor configurado ainda, a área de teste funciona com o nome padrão
		tutor: respTutor.ok ? ((await respTutor.json()) as Tutor) : null
	};
};
