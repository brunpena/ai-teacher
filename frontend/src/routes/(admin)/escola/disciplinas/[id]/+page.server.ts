import { lerDaApi } from '#lib/server/dados.ts';
import type { Acesso, AlunoDisciplina, DisciplinaDetalhe, Membro } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// RF-15 e RF-45: o admin também vê código, estado da senha e lista de alunos.
export const load: PageServerLoad = async (event) => {
	const base = `/disciplinas/${event.params.id}`;
	const [disciplina, membros, acesso, alunos] = await Promise.all([
		lerDaApi<DisciplinaDetalhe>(event, base),
		lerDaApi<Membro[]>(event, '/escolas/membros?papel=professor&ativo=true'),
		lerDaApi<Acesso>(event, `${base}/acesso`),
		lerDaApi<AlunoDisciplina[]>(event, `${base}/alunos`)
	]);
	return { disciplina, professoresDaEscola: membros, acesso, alunos };
};
