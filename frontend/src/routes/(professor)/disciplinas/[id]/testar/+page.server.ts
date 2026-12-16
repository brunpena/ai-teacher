import { lerDaApi, pedirApi } from '#lib/server/api.ts';
import type { DisciplinaDetalhe, Tutor } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-15, RF-24: disciplina e tutor para a área de teste. As conversas carregam no navegador.
export const load: PageServerLoad = async (event) => {
	const id = event.params.id;
	const [disciplina, tutor] = await Promise.all([
		lerDaApi<DisciplinaDetalhe>(event, `/disciplinas/${id}`, {
			padrao: 'Não foi possível abrir a disciplina.',
			naoEncontrado: 'Disciplina não encontrada.'
		}),
		pedirApi<Tutor>(event, `/disciplinas/${id}/tutor`)
	]);
	// Sem tutor configurado ainda, a área de teste funciona com o nome padrão
	return { disciplina, tutor: tutor.ok ? tutor.dados : null };
};
