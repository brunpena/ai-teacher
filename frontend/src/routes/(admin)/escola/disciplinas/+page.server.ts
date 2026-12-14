import { lerDaApi } from '#lib/server/dados.ts';
import type { Disciplina } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async (event) => ({
	disciplinas: await lerDaApi<Disciplina[]>(event, '/disciplinas')
});
