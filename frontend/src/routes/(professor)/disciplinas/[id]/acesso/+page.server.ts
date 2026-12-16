import { lerDaApi } from '#lib/server/api.ts';
import type { Acesso, AlunoDisciplina } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// UC-10 e RF-45: código, estado da senha (nunca a senha) e lista de alunos.
export const load: PageServerLoad = async (event) => {
	const base = `/disciplinas/${event.params.id}`;
	const [acesso, alunos] = await Promise.all([
		lerDaApi<Acesso>(event, `${base}/acesso`, {
			padrao: 'Não foi possível carregar o acesso da disciplina.'
		}),
		lerDaApi<AlunoDisciplina[]>(event, `${base}/alunos`, {
			padrao: 'Não foi possível carregar os alunos.'
		})
	]);
	return { acesso, alunos };
};
