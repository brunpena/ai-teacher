import type { RequestEvent } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';
import type { Material } from '#tipos/materiais.ts';

/**
 * Carga inicial do acervo da disciplina (UC-14, UC-25), usada pelas abas do professor
 * (tutor, listas, acompanhamento, provas antigas). Depois disso o hook consulta pelo proxy /api.
 */
export async function carregarAcervo(event: RequestEvent<{ id: string }>) {
	const { id } = event.params;
	try {
		const resposta = await chamarApi(event, `/disciplinas/${id}/materiais`);
		if (!resposta.ok) return { disciplinaId: id, materiais: [] as Material[], falhou: true };
		return { disciplinaId: id, materiais: (await resposta.json()) as Material[], falhou: false };
	} catch {
		return { disciplinaId: id, materiais: [] as Material[], falhou: true };
	}
}
