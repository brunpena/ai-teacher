import { error } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';
import type { Acesso, AlunoDisciplina } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-10 e RF-45: código, estado da senha (nunca a senha) e lista de alunos.
export const load: PageServerLoad = async (event) => {
	const base = `/disciplinas/${event.params.id}`;
	const [acesso, alunos] = await Promise.all([
		chamarApi(event, `${base}/acesso`),
		chamarApi(event, `${base}/alunos`)
	]);
	if (!acesso.ok) error(acesso.status, 'Não foi possível carregar o acesso da disciplina.');
	if (!alunos.ok) error(alunos.status, 'Não foi possível carregar os alunos.');
	return {
		acesso: (await acesso.json()) as Acesso,
		alunos: (await alunos.json()) as AlunoDisciplina[]
	};
};
