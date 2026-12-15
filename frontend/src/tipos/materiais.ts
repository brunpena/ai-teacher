/** Espelha os schemas de backend/app/modules/materiais/schemas.py. */

export type TipoMaterial = 'slide' | 'apostila' | 'lista' | 'prova' | 'codigo' | 'outro';

/** Processamento do material no worker: o front consulta até virar "pronto" ou "erro". */
export type StatusMaterial = 'pendente' | 'processando' | 'pronto' | 'erro';

/**
 * Onde o arquivo aparece no acervo da disciplina (UC-25, RN-18 a RN-21). Ao menos um ligado.
 * `prova_visivel_aluno` só vale com `em_provas_antigas`.
 */
export interface Destinos {
	no_tutor: boolean;
	em_listas: boolean;
	em_acompanhamento: boolean;
	em_provas_antigas: boolean;
	prova_visivel_aluno: boolean;
}

/** Abas do acervo do professor: cada uma mostra os arquivos com aquele destino ligado. */
export type Destino = 'tutor' | 'listas' | 'acompanhamento' | 'provas_antigas';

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
export interface MaterialConfirmar extends Partial<Destinos> {
	material_id: string;
	titulo?: string | null;
	tipo: TipoMaterial;
	nome_arquivo: string;
	sha256?: string | null;
	substituir_id?: string | null;
}

/** `MaterialAtualizar` (UC-25): liga e desliga destinos, corrige título e tipo. */
export interface MaterialAtualizar extends Partial<Destinos> {
	titulo?: string;
	tipo?: TipoMaterial;
}

/** `MaterialOut` (UC-14, RF-22). `status` é o processamento para o tutor; fora dele fica "pronto". */
export interface Material extends Destinos {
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

/** Onde o aluno vê o arquivo (RN-19). */
export type SecaoAluno = 'listas' | 'acompanhamento' | 'provas_antigas';

/** `MaterialPublicadoOut` (UC-26): o que o aluno vê, sem status nem erro. */
export interface MaterialPublicado {
	id: string;
	disciplina_id: string;
	titulo: string;
	tipo: TipoMaterial;
	secoes: SecaoAluno[];
	paginas: number | null;
	tamanho_bytes: number;
	mime: string;
	criado_em: string;
	/** O tutor leu este arquivo: no chat ao lado ele conhece as questões (UC-27). */
	tutor_conhece: boolean;
}

/** `DownloadUrlOut`: link temporário para baixar o arquivo. */
export interface DownloadUrl {
	url: string;
	expira_em: string;
}
