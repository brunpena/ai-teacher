/**
 * Espelha backend/app/modules/estatisticas/schemas.py.
 * RN-08: nenhum tipo do painel tem nome, e-mail ou id de aluno, conversa ou mensagem.
 */

export interface PerguntasNoDia {
	/** Dia no fuso de FUSO_LIMITE_DIARIO (AAAA-MM-DD). */
	data: string;
	perguntas: number;
}

export interface AssuntoPerguntado {
	assunto: string;
	perguntas: number;
}

export interface PerguntaSemFonte {
	pergunta: string;
	/** Pergunta completa usada na busca (RF-43), útil quando a original era uma continuação. */
	pergunta_reescrita: string | null;
	assunto: string | null;
	data: string;
}

export interface RespostaAvaliadaNegativamente {
	pergunta: string | null;
	resposta: string;
	data: string;
}

/** `PainelDisciplina` (UC-16, RF-38, RF-39). */
export interface Painel {
	dias: number;
	desde: string;
	ate: string;
	alunos_ativos: number;
	perguntas: number;
	respostas_sem_fonte: number;
	avaliacoes_positivas: number;
	avaliacoes_negativas: number;
	perguntas_por_dia: PerguntasNoDia[];
	assuntos: AssuntoPerguntado[];
	sem_fonte: PerguntaSemFonte[];
	avaliadas_negativamente: RespostaAvaliadaNegativamente[];
}

/** `UsoDaEscola` (RNF-11): uso de tokens de IA e alunos ativos de uma escola. */
export interface UsoDaEscola {
	escola_id: string;
	nome: string;
	slug: string;
	tokens_entrada: number;
	tokens_saida: number;
	alunos_ativos: number;
	/** (entrada + saída) / alunos ativos; nulo quando não houve aluno ativo. */
	tokens_por_aluno_ativo: number | null;
}

/** `UsoPorEscola` (RNF-11, superadmin). */
export interface UsoPorEscola {
	dias: number;
	desde: string;
	ate: string;
	escolas: UsoDaEscola[];
}
