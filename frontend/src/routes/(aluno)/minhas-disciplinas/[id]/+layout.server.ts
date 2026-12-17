import { lerDaApi, pedirApi } from '#lib/server/api.ts';
import type { DisciplinaDetalhe, MaterialPublicado } from '#tipos/index.ts';
import type { LayoutServerLoad } from './$types';

/**
 * Disciplina do aluno (UC-18, UC-26): nome, tutor, liberado, arquivada, e os arquivos que o
 * professor publicou (listas, acompanhamento, provas liberadas), que decidem as abas.
 * As conversas carregam no navegador.
 */
export const load: LayoutServerLoad = async (event) => {
	const { id } = event.params;
	const [disciplina, publicados] = await Promise.all([
		lerDaApi<DisciplinaDetalhe>(event, `/disciplinas/${id}`, {
			padrao: 'Não foi possível abrir a disciplina. Tente de novo.',
			naoEncontrado: 'Disciplina não encontrada ou você não está matriculado nela.'
		}),
		pedirApi<MaterialPublicado[]>(event, `/disciplinas/${id}/materiais/publicados`)
	]);
	return {
		disciplina,
		publicados: publicados.ok ? publicados.dados : [],
		publicadosFalhou: !publicados.ok
	};
};
