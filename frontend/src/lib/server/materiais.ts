import type { RequestEvent } from '@sveltejs/kit';
import { pedirApi } from '#lib/server/api.ts';
import type { Material } from '#tipos/materiais.ts';

/**
 * Carga inicial do acervo da disciplina (UC-14, UC-25), usada pelas abas do professor
 * (tutor, listas, acompanhamento, provas antigas). Depois disso o hook consulta pelo proxy /api.
 */
export async function carregarAcervo(event: RequestEvent<{ id: string }>) {
	const { id } = event.params;
	const resultado = await pedirApi<Material[]>(event, `/disciplinas/${id}/materiais`);
	return {
		disciplinaId: id,
		materiais: resultado.ok ? resultado.dados : [],
		falhou: !resultado.ok
	};
}
