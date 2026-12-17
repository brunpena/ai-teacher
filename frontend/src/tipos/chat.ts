/** Espelha os schemas de backend/app/modules/chat/schemas.py. */

/** `ConversaOut`. `teste` é verdadeiro só na área de teste do professor. */
export interface Conversa {
	id: string;
	disciplina_id: string;
	titulo: string | null;
	teste: boolean;
	/** Arquivo aberto ao lado do chat quando a conversa começou (UC-27). */
	material_id: string | null;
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
export type EventoChat = 'inicio' | 'token' | 'substituir' | 'fontes' | 'fim' | 'erro';

/** `inicio`: `mensagem_id` é a pergunta salva; `restantes`, as mensagens que ainda cabem no dia (null na área de teste). */
export interface EventoInicio {
	mensagem_id: number;
	conversa_id: string;
	restantes: number | null;
}

/** `token`: um pedaço do texto da resposta (RF-30). */
export interface EventoToken {
	texto: string;
}

/**
 * `substituir`: o texto já mostrado deve ser trocado por este. O servidor parou a resposta
 * porque ela começou a revelar as regras do tutor ou as instruções do professor.
 */
export interface EventoSubstituir {
	texto: string;
}

/** `fontes`: fontes usadas na resposta (RF-31). Lista vazia quando a resposta não tem fonte (RN-05). */
export interface EventoFontes {
	fontes: Fonte[];
}

/** `fim`: `mensagem_id` é a resposta do tutor salva. */
export interface EventoFim {
	mensagem_id: number;
	tokens_entrada: number;
	tokens_saida: number;
	latencia_ms: number | null;
	sem_fonte: boolean;
}

/** `erro`: falha depois do início do stream; a pergunta ficou salva e pode ser tentada de novo. */
export interface EventoErro {
	code: string;
	message: string;
	mensagem_id: number;
	pode_tentar_novamente: boolean;
}

/** Estado do avatar do tutor, o livro (DESIGN.md, seção 7.2). Só do front. */
export type EstadoAvatar = 'inativo' | 'processando' | 'respondendo';
