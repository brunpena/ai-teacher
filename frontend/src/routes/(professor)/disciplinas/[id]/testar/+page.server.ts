import { chamarApi } from '#lib/server/api.ts';
import type { Tutor } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-15, RF-24: tutor para a área de teste. A disciplina vem do layout e as conversas
// carregam no navegador.
export const load: PageServerLoad = async (event) => {
	const resposta = await chamarApi(event, `/disciplinas/${event.params.id}/tutor`);
	// Sem tutor configurado ainda, a área de teste funciona com o nome padrão
	return { tutor: resposta.ok ? ((await resposta.json()) as Tutor) : null };
};
