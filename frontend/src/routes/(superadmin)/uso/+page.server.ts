import { pedirApi } from '#lib/server/api.ts';
import { PERIODOS_PAINEL_DIAS } from '#lib/periodos.ts';
import type { UsoPorEscola } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// RNF-11: uso de tokens e alunos ativos por escola. O período vem em ?dias= e só aceita
// os valores de PERIODOS_PAINEL_DIAS; sem ele (ou inválido), usa o maior período.
export const load: PageServerLoad = async (event) => {
	const pedido = Number(event.url.searchParams.get('dias'));
	const dias = PERIODOS_PAINEL_DIAS.includes(pedido) ? pedido : Math.max(...PERIODOS_PAINEL_DIAS);

	const resultado = await pedirApi<UsoPorEscola>(event, `/superadmin/uso?dias=${dias}`);
	const uso = resultado.ok ? resultado.dados : null;
	return { uso, dias, periodos: PERIODOS_PAINEL_DIAS, falhou: !resultado.ok };
};
