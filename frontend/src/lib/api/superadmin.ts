import { api } from '#lib/api-client.ts';
import type {
	EscolaCadastrada,
	EscolaCadastrar,
	EscolaNaLista,
	UsoPorEscola
} from '#tipos/index.ts';

/** Conector de `/superadmin` (UC-06, RNF-11). Só para o superadmin. */
export const superadminApi = {
	/** GET /superadmin/escolas: painel global de escolas */
	listarEscolas: () => api.get<EscolaNaLista[]>('/superadmin/escolas'),

	/** POST /superadmin/escolas: cadastra escola e convida o primeiro admin (UC-06, RF-10) */
	cadastrarEscola: (dados: EscolaCadastrar) =>
		api.post<EscolaCadastrada>('/superadmin/escolas', dados),

	/** GET /superadmin/uso?dias= : tokens de IA e alunos ativos por escola (RNF-11) */
	usoPorEscola: (dias?: number) => api.get<UsoPorEscola>('/superadmin/uso', { dias })
};
