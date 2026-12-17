import { lerDaApi } from '#lib/server/api.ts';
import type { Membro } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async (event) => ({
	membros: await lerDaApi<Membro[]>(event, '/escolas/membros')
});
