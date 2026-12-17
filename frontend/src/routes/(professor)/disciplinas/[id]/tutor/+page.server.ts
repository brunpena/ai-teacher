import { lerDaApi } from '#lib/server/api.ts';
import type { Tutor } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-12: carrega a configuração atual do tutor da disciplina.
export const load: PageServerLoad = async (event) => ({
	tutor: await lerDaApi<Tutor>(event, `/disciplinas/${event.params.id}/tutor`, {
		padrao: 'Não foi possível carregar o tutor.'
	})
});
