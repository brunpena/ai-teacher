import { lerDaApi } from '#lib/server/dados.ts';
import type { ConviteNaLista } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async (event) => ({
	convites: await lerDaApi<ConviteNaLista[]>(event, '/escolas/convites')
});
