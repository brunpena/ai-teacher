import { lerDaApi } from '#lib/server/dados.ts';
import type { ResumoEscola } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// Visão geral da escola: só as contagens, numa chamada leve (/escolas/resumo), sem baixar
// a lista de membros com nome e e-mail de todo mundo.
export const load: PageServerLoad = async (event) => {
	const resumo = await lerDaApi<ResumoEscola>(event, '/escolas/resumo');
	return {
		membrosAtivos: resumo.membros_ativos,
		professores: resumo.professores,
		alunos: resumo.alunos,
		convitesPendentes: resumo.convites_pendentes,
		disciplinasAtivas: resumo.disciplinas_ativas
	};
};
