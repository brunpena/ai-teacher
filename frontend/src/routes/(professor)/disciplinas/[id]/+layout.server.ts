import { error } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';
import type { DisciplinaDetalhe } from '#tipos/index.ts';
import type { LayoutServerLoad } from './$types';

/**
 * Disciplina aberta pelo professor (UC-15, UC-16). Carrega uma vez por disciplina: o SvelteKit
 * só roda este load de novo quando o `id` muda, então trocar de aba não chama a API de novo.
 * As abas que precisam do nome ou do estado (painel, testar) leem `data.disciplina`.
 */
export const load: LayoutServerLoad = async (event) => {
	const resposta = await chamarApi(event, `/disciplinas/${event.params.id}`);
	if ([403, 404, 422].includes(resposta.status)) error(404, 'Disciplina não encontrada.');
	if (!resposta.ok) error(resposta.status, 'Não foi possível abrir a disciplina.');
	return { disciplina: (await resposta.json()) as DisciplinaDetalhe };
};
