import { chamarApi } from '#lib/server/api.ts';
import type { Material } from '#tipos/materiais.ts';
import type { PageServerLoad } from './$types';

// Carga inicial da lista (UC-14). Depois disso o hook consulta pelo proxy /api.
export const load: PageServerLoad = async (event) => {
	const { id } = event.params;
	try {
		const resposta = await chamarApi(event, `/disciplinas/${id}/materiais`);
		if (!resposta.ok) return { disciplinaId: id, materiais: [] as Material[], falhou: true };
		return { disciplinaId: id, materiais: (await resposta.json()) as Material[], falhou: false };
	} catch {
		return { disciplinaId: id, materiais: [] as Material[], falhou: true };
	}
};
