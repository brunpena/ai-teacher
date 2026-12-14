import { api } from '#lib/api-client.ts';
import type {
	ConvidarMembros,
	ConviteEnviado,
	ConviteNaLista,
	ConvitesCriados,
	Membro,
	StatusConvite,
	PapelMembro
} from '#tipos/index.ts';

/** Conector de `/escolas`: convites e membros da escola ativa (UC-08). */
export const escolasApi = {
	/** GET /escolas/convites?status= (RF-12) */
	listarConvites: (status?: StatusConvite) =>
		api.get<ConviteNaLista[]>('/escolas/convites', { status }),

	/** POST /escolas/convites: um e-mail ou uma lista colada (RF-11) */
	convidar: (dados: ConvidarMembros) => api.post<ConvitesCriados>('/escolas/convites', dados),

	/** POST /escolas/convites/{id}/reenviar */
	reenviarConvite: (conviteId: string) =>
		api.post<ConviteEnviado>(`/escolas/convites/${conviteId}/reenviar`),

	/** GET /escolas/membros?papel=&ativo= (RF-16) */
	listarMembros: (filtros: { papel?: PapelMembro; ativo?: boolean } = {}) =>
		api.get<Membro[]>('/escolas/membros', filtros),

	/** POST /escolas/membros/{id}/desativar */
	desativarMembro: (usuarioId: string) =>
		api.post<Membro>(`/escolas/membros/${usuarioId}/desativar`),

	/** POST /escolas/membros/{id}/reativar */
	reativarMembro: (usuarioId: string) => api.post<Membro>(`/escolas/membros/${usuarioId}/reativar`)
};
