import { error } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';
import type { EscolaNaLista } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-06 / RF-10: painel de escolas. A lista vem do servidor; o cadastro é feito no navegador
// (conector superadminApi) e a página recarrega a lista com invalidateAll().
export const load: PageServerLoad = async (event) => {
	const resposta = await chamarApi(event, '/superadmin/escolas');
	if (!resposta.ok) error(resposta.status, 'Não foi possível carregar as escolas.');
	const escolas = (await resposta.json()) as EscolaNaLista[];
	return { escolas };
};
