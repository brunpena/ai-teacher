/** Espelha os schemas de backend/app/modules/chat/schemas.py. */

/** `ConversaOut`. `teste` é verdadeiro só na área de teste do professor. */
export interface Conversa {
	id: string;
	disciplina_id: string;
	titulo: string | null;
	teste: boolean;
	criado_em: string;
	atualizado_em: string;
}

/** `FonteOut` (RF-31, UC-19). `removido`: o material saiu da disciplina (RN-12). */
export interface Fonte {
	chunk_id: number | null;
	material_id: string;
	titulo: string;
	pagina: number | null;
	removido: boolean;
}

/** `MensagemOut`. Uma pergunta do aluno sem resposta por falha do provedor traz `pode_tentar_novamente`. */
export interface Mensagem {
	id: number;
	autor: 'aluno' | 'tutor';
	conteudo: string;
	fontes: Fonte[];
	avaliacao: number | null;
	criado_em: string;
	pode_tentar_novamente: boolean;
}

/** `MensagemEnviar` (UC-18). O tamanho máximo fica em `MAX_CARACTERES_MENSAGEM`. */
export interface MensagemEnviar {
	conteudo: string;
}

/** `AvaliacaoEnviar` (RF-33): útil (1) ou não útil (-1). */
export interface AvaliacaoEnviar {
	valor: 1 | -1;
}

/** `AvaliacaoOut`. */
export interface Avaliacao {
	mensagem_id: number;
	avaliacao: number;
}

/** Nomes dos eventos SSE de `POST .../mensagens` (o corpo de cada um é JSON numa linha). */
export type EventoChat = 'inicio' | 'token' | 'fontes' | 'fim' | 'erro';
