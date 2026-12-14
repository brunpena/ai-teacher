import { chamarApi } from '#lib/server/api.ts';
import { PERIODOS_USO_DIAS } from '#lib/periodos.ts';
import type { UsoPorEscola } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// RNF-11: uso de tokens e alunos ativos por escola. O período vem em ?dias= e só aceita
// os valores de PERIODOS_USO_DIAS; sem ele (ou inválido), usa o maior período.
export const load: PageServerLoad = async (event) => {
	const pedido = Number(event.url.searchParams.get('dias'));
	const dias = PERIODOS_USO_DIAS.includes(pedido) ? pedido : Math.max(...PERIODOS_USO_DIAS);

	const resposta = await chamarApi(event, `/superadmin/uso?dias=${dias}`);
	const uso = resposta.ok ? ((await resposta.json()) as UsoPorEscola) : null;
	return { uso, dias, periodos: PERIODOS_USO_DIAS, falhou: !resposta.ok };
};
