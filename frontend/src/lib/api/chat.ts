import { api } from '#lib/api-client.ts';
import type { Avaliacao, AvaliacaoEnviar, Conversa, Mensagem } from '#tipos/index.ts';

/**
 * Conector do chat com o tutor (UC-15, UC-19, UC-20). Com `teste = true` a rota
 * vai para a área de teste do professor (`/teste/conversas`).
 */

/** Caminho base das conversas: aluno ou área de teste. */
function base(disciplinaId: string, teste: boolean): string {
	return teste
		? `/disciplinas/${disciplinaId}/teste/conversas`
		: `/disciplinas/${disciplinaId}/conversas`;
}

export const chatApi = {
	/** GET /disciplinas/{id}/conversas (RF-34) */
	listarConversas: (disciplinaId: string, teste = false) =>
		api.get<Conversa[]>(base(disciplinaId, teste)),

	/** POST /disciplinas/{id}/conversas */
	criarConversa: (disciplinaId: string, teste = false) =>
		api.post<Conversa>(base(disciplinaId, teste)),

	/** GET /disciplinas/{id}/conversas/{conversaId}/mensagens: histórico com fontes (UC-19) */
	listarMensagens: (disciplinaId: string, conversaId: string, teste = false) =>
		api.get<Mensagem[]>(`${base(disciplinaId, teste)}/${conversaId}/mensagens`),

	/** POST .../mensagens/{mensagemId}/avaliacao: útil (1) ou não útil (-1), pode trocar (RF-33). Só aluno. */
	avaliar: (disciplinaId: string, conversaId: string, mensagemId: number, dados: AvaliacaoEnviar) =>
		api.post<Avaliacao>(
			`${base(disciplinaId, false)}/${conversaId}/mensagens/${mensagemId}/avaliacao`,
			dados
		),

	/**
	 * Caminho do POST de mensagem, que responde em SSE (não é JSON, então não passa
	 * por `api`). Use com `fetch` no navegador: o corpo é `{ conteudo }`.
	 */
	urlMensagens: (disciplinaId: string, conversaId: string, teste = false): string =>
		`/api${base(disciplinaId, teste)}/${conversaId}/mensagens`,

	/**
	 * Caminho do POST que gera de novo a resposta de uma pergunta que ficou sem resposta
	 * (UC-18, falha do provedor). Também responde em SSE e não leva corpo.
	 */
	urlTentarNovamente: (
		disciplinaId: string,
		conversaId: string,
		mensagemId: number,
		teste = false
	): string =>
		`/api${base(disciplinaId, teste)}/${conversaId}/mensagens/${mensagemId}/tentar-novamente`
};
