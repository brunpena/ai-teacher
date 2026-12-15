import { error } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';
import type { DisciplinaDetalhe, MaterialPublicado } from '#tipos/index.ts';
import type { LayoutServerLoad } from './$types';

/**
 * Disciplina do aluno (UC-18, UC-26): nome, tutor, liberado, arquivada, e os arquivos que o
 * professor publicou (listas, acompanhamento, provas liberadas), que decidem as abas.
 * As conversas carregam no navegador.
 */
export const load: LayoutServerLoad = async (event) => {
	const { id } = event.params;
	const resposta = await chamarApi(event, `/disciplinas/${id}`);
	if (resposta.status === 404 || resposta.status === 403 || resposta.status === 422) {
		error(404, 'Disciplina não encontrada ou você não está matriculado nela.');
	}
	if (!resposta.ok) error(resposta.status, 'Não foi possível abrir a disciplina. Tente de novo.');
	const disciplina = (await resposta.json()) as DisciplinaDetalhe;

	let publicados: MaterialPublicado[] = [];
	let publicadosFalhou = false;
	try {
		const lista = await chamarApi(event, `/disciplinas/${id}/materiais/publicados`);
		if (lista.ok) publicados = (await lista.json()) as MaterialPublicado[];
		else publicadosFalhou = true;
	} catch {
		publicadosFalhou = true;
	}
	return { disciplina, publicados, publicadosFalhou };
};
