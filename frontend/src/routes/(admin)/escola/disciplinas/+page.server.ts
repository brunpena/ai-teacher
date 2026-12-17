import { lerDaApi } from '#lib/server/api.ts';
import type { Disciplina } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async (event) => ({
	disciplinas: await lerDaApi<Disciplina[]>(event, '/disciplinas')
});
