import { error } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';
import type { Tutor } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-12: carrega a configuração atual do tutor da disciplina.
export const load: PageServerLoad = async (event) => {
	const resposta = await chamarApi(event, `/disciplinas/${event.params.id}/tutor`);
	if (!resposta.ok) error(resposta.status, 'Não foi possível carregar o tutor.');
	return { tutor: (await resposta.json()) as Tutor };
};
