import { lerDaApi } from '#lib/server/api.ts';
import type { DisciplinaDetalhe } from '#tipos/index.ts';
import type { LayoutServerLoad } from './$types';

/**
 * Disciplina aberta pelo professor (UC-15, UC-16). Carrega uma vez por disciplina: o SvelteKit
 * só roda este load de novo quando o `id` muda, então trocar de aba não chama a API de novo.
 * As abas que precisam do nome ou do estado (painel, testar) leem `data.disciplina`.
 */
export const load: LayoutServerLoad = async (event) => ({
	disciplina: await lerDaApi<DisciplinaDetalhe>(event, `/disciplinas/${event.params.id}`, {
		padrao: 'Não foi possível abrir a disciplina.',
		naoEncontrado: 'Disciplina não encontrada.'
	})
});
