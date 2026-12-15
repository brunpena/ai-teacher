import { api } from '#lib/api-client.ts';
import type {
	DownloadUrl,
	Material,
	MaterialAtualizar,
	MaterialConfirmar,
	MaterialPublicado,
	UploadUrl,
	UploadUrlPedido
} from '#tipos/index.ts';

/**
 * Conector de `/disciplinas/{id}/materiais` (UC-13, UC-14). O `PUT` do arquivo vai
 * direto ao storage (URL de `gerarUploadUrl`), fora deste conector.
 */
export const materiaisApi = {
	/** POST /disciplinas/{id}/materiais/upload-url: passo 1 do envio (professor atribuído) */
	gerarUploadUrl: (disciplinaId: string, dados: UploadUrlPedido) =>
		api.post<UploadUrl>(`/disciplinas/${disciplinaId}/materiais/upload-url`, dados),

	/** POST /disciplinas/{id}/materiais: passo 2, registra o material e começa o processamento */
	criar: (disciplinaId: string, dados: MaterialConfirmar) =>
		api.post<Material>(`/disciplinas/${disciplinaId}/materiais`, dados),

	/** GET /disciplinas/{id}/materiais (RF-22) */
	listar: (disciplinaId: string) => api.get<Material[]>(`/disciplinas/${disciplinaId}/materiais`),

	/** GET /disciplinas/{id}/materiais/{materialId}: status do processamento */
	obter: (disciplinaId: string, materialId: string) =>
		api.get<Material>(`/disciplinas/${disciplinaId}/materiais/${materialId}`),

	/** GET /disciplinas/{id}/materiais/{materialId}/download-url */
	urlDownload: (disciplinaId: string, materialId: string) =>
		api.get<DownloadUrl>(`/disciplinas/${disciplinaId}/materiais/${materialId}/download-url`),

	/** PATCH /disciplinas/{id}/materiais/{materialId}: liga e desliga destinos (UC-25) */
	atualizar: (disciplinaId: string, materialId: string, dados: MaterialAtualizar) =>
		api.patch<Material>(`/disciplinas/${disciplinaId}/materiais/${materialId}`, dados),

	/** GET /disciplinas/{id}/materiais/publicados: listas, acompanhamento e provas liberadas (aluno, UC-26) */
	listarPublicados: (disciplinaId: string) =>
		api.get<MaterialPublicado[]>(`/disciplinas/${disciplinaId}/materiais/publicados`),

	/** GET /disciplinas/{id}/materiais/publicados/{materialId}/download-url (aluno) */
	urlDownloadPublicado: (disciplinaId: string, materialId: string) =>
		api.get<DownloadUrl>(
			`/disciplinas/${disciplinaId}/materiais/publicados/${materialId}/download-url`
		),

	/** DELETE /disciplinas/{id}/materiais/{materialId} (RF-23). Responde 204. */
	remover: (disciplinaId: string, materialId: string) =>
		api.delete<void>(`/disciplinas/${disciplinaId}/materiais/${materialId}`)
};
