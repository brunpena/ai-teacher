/** Espelha os schemas de backend/app/modules/materiais/schemas.py. */

export type TipoMaterial = 'slide' | 'apostila' | 'lista' | 'prova' | 'codigo' | 'outro';

/** Processamento do material no worker: o front consulta até virar "pronto" ou "erro". */
export type StatusMaterial = 'pendente' | 'processando' | 'pronto' | 'erro';

/** `UploadUrlPedido` (UC-13, passo 1). `sha256` é calculado no navegador para avisar de arquivo repetido. */
export interface UploadUrlPedido {
	nome_arquivo: string;
	tipo: TipoMaterial;
	tamanho_bytes: number;
	content_type: string;
	sha256?: string | null;
	substituir_id?: string | null;
}

/** `UploadUrlOut`: URL para o `PUT` direto no storage, com os headers exatos a enviar. */
export interface UploadUrl {
	material_id: string;
	url: string;
	metodo: 'PUT';
	headers: Record<string, string>;
	expira_em: string;
}

/** `MaterialConfirmar` (UC-13, passo 2): o arquivo já está no storage. */
export interface MaterialConfirmar {
	material_id: string;
	titulo?: string | null;
	tipo: TipoMaterial;
	nome_arquivo: string;
	sha256?: string | null;
	substituir_id?: string | null;
}

/** `MaterialOut` (UC-14, RF-22). */
export interface Material {
	id: string;
	disciplina_id: string;
	titulo: string;
	tipo: TipoMaterial;
	status: StatusMaterial;
	erro: string | null;
	paginas: number | null;
	tamanho_bytes: number;
	mime: string;
	criado_em: string;
	processado_em: string | null;
}

/** `DownloadUrlOut`: link temporário para baixar o arquivo. */
export interface DownloadUrl {
	url: string;
	expira_em: string;
}
