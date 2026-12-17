import { lerDaApi } from '#lib/server/api.ts';
import type { Disciplina } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-16 / início do professor: a API devolve só as disciplinas em que ele dá aula.
export const load: PageServerLoad = async (event) => ({
	disciplinas: await lerDaApi<Disciplina[]>(event, '/disciplinas', {
		padrao: 'Não foi possível carregar as disciplinas.'
	})
});
