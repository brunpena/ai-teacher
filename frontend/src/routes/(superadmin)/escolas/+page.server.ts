import { lerDaApi } from '#lib/server/api.ts';
import type { EscolaNaLista } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-06 / RF-10: painel de escolas. A lista vem do servidor; o cadastro é feito no navegador
// (conector superadminApi) e a página recarrega a lista com invalidateAll().
export const load: PageServerLoad = async (event) => ({
	escolas: await lerDaApi<EscolaNaLista[]>(event, '/superadmin/escolas', {
		padrao: 'Não foi possível carregar as escolas.'
	})
});
