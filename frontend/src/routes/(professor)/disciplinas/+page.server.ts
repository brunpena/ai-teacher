import { error } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';
import type { Disciplina } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-16 / início do professor: a API devolve só as disciplinas em que ele dá aula.
export const load: PageServerLoad = async (event) => {
	const resposta = await chamarApi(event, '/disciplinas');
	if (!resposta.ok) error(resposta.status, 'Não foi possível carregar as disciplinas.');
	const disciplinas = (await resposta.json()) as Disciplina[];
	return { disciplinas };
};
