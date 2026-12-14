import { api } from '#lib/api-client.ts';
import type { Painel } from '#tipos/index.ts';

/** Conector do painel da disciplina (UC-16, RF-38, RF-39). Sem dados de aluno (RN-08). */
export const estatisticasApi = {
	/** GET /disciplinas/{id}/painel?dias= (padrão: o menor período de PERIODOS_PAINEL_DIAS) */
	painel: (disciplinaId: string, dias?: number) =>
		api.get<Painel>(`/disciplinas/${disciplinaId}/painel`, { dias })
};
