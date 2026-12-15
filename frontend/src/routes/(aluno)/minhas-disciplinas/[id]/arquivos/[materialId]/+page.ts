import { error } from '@sveltejs/kit';
import type { PageLoad } from './$types';

// UC-27: só abre arquivo publicado nesta disciplina (RN-19); a lista vem do layout.
export const load: PageLoad = async ({ params, parent }) => {
	const { publicados } = await parent();
	const arquivo = publicados.find((m) => m.id === params.materialId);
	if (!arquivo) error(404, 'Arquivo não encontrado ou não publicado pelo professor.');
	return { arquivo };
};
