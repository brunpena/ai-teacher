import { lerDaApi } from '#lib/server/dados.ts';
import type { ConviteNaLista, Disciplina, Membro } from '#tipos/index.ts';
import type { PageServerLoad } from './$types';

// Visão geral calculada a partir das listas que a API já tem (sem endpoint de estatísticas).
export const load: PageServerLoad = async (event) => {
	const [membros, convites, disciplinas] = await Promise.all([
		lerDaApi<Membro[]>(event, '/escolas/membros'),
		lerDaApi<ConviteNaLista[]>(event, '/escolas/convites?status=pendente'),
		lerDaApi<Disciplina[]>(event, '/disciplinas?arquivada=false')
	]);
	return {
		membrosAtivos: membros.filter((m) => m.ativo).length,
		professores: membros.filter((m) => m.ativo && m.papel === 'professor').length,
		alunos: membros.filter((m) => m.ativo && m.papel === 'aluno').length,
		convitesPendentes: convites.length,
		disciplinasAtivas: disciplinas.length
	};
};
