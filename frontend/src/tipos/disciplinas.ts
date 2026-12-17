/** Espelha os schemas de backend/app/modules/disciplinas/schemas.py. */

export type NivelAjuda = 'dica' | 'guiado' | 'completo';

/** `DisciplinaOut`: linha da lista. `codigo_acesso` e `entradas_abertas` só vêm para admin e professor. */
export interface Disciplina {
	id: string;
	nome: string;
	codigo: string | null;
	periodo: string | null;
	descricao: string | null;
	arquivada: boolean;
	arquivada_em: string | null;
	criado_em: string;
	tutor_nome: string | null;
	/** RN-10: o aluno só conversa quando há material pronto. */
	tutor_liberado: boolean;
	codigo_acesso?: string | null;
	entradas_abertas?: boolean | null;
	/** Só com `?com_professores=true` (cards do aluno, RF-28). */
	professores?: Professor[] | null;
}

/** `ProfessorOut`: `email` só para admin e professor; o aluno vê só o nome. */
export interface Professor {
	usuario_id: string;
	nome: string;
	email: string | null;
}

/** `DisciplinaDetalhe`: com professores. Contagens só para admin e professor. */
export interface DisciplinaDetalhe extends Disciplina {
	professores: Professor[];
	total_alunos?: number | null;
	materiais_prontos?: number | null;
}

/** `DisciplinaCriada`: a senha gerada aparece só aqui e na troca de senha (RN-16). */
export interface DisciplinaCriada extends DisciplinaDetalhe {
	senha_acesso: string;
}

/** `DisciplinaCriar` (UC-09, RF-13). */
export interface DisciplinaCriar {
	nome: string;
	codigo?: string | null;
	periodo?: string | null;
	descricao?: string | null;
}

/** `DisciplinaAtualizar`: só os campos enviados mudam. `null` apaga um campo opcional. */
export interface DisciplinaAtualizar {
	nome?: string | null;
	codigo?: string | null;
	periodo?: string | null;
	descricao?: string | null;
}

/** `AtribuirProfessor` (RF-14). */
export interface AtribuirProfessor {
	usuario_id: string;
}

/** `AcessoOut` (UC-10, RF-15): a senha não volta, só se já foi definida. */
export interface Acesso {
	codigo_acesso: string;
	entradas_abertas: boolean;
	senha_definida: boolean;
	/** Mínimo da senha definida pelo professor (arquivo de limites do backend). */
	senha_minimo: number;
}

/** `SenhaAcessoOut`: `Acesso` mais a senha em texto, que aparece só nesta resposta. */
export interface SenhaAcesso extends Acesso {
	senha_acesso: string;
}

/** `AcessoAtualizar` (UC-10). */
export interface AcessoAtualizar {
	codigo_acesso?: string | null;
	entradas_abertas?: boolean | null;
}

/** `SenhaAcessoTrocar`: sem `senha`, o sistema gera uma. */
export interface SenhaAcessoTrocar {
	senha?: string | null;
}

/** `EntrarComCodigo` (UC-24): aluno logado entra com código e senha da disciplina. */
export interface EntrarComCodigo {
	codigo: string;
	senha: string;
}

/** `AlunoNaDisciplina` (RF-45). `removida_em` preenchido quando a matrícula foi removida. */
export interface AlunoDisciplina {
	usuario_id: string;
	nome: string;
	email: string;
	entrou_em: string;
	ativa: boolean;
	removida_em: string | null;
}

/** `TutorOut` (UC-12, RF-19, RF-20). `aviso` explica o motivo quando `liberado` é falso. */
export interface Tutor {
	disciplina_id: string;
	nome: string;
	instrucoes: string;
	nivel_ajuda: NivelAjuda;
	nao_resolver_provas: boolean;
	atualizado_em: string;
	liberado: boolean;
	aviso: string | null;
}

/** `TutorConfigurar` (UC-12). */
export interface TutorConfigurar {
	nome: string;
	instrucoes?: string;
	nivel_ajuda: NivelAjuda;
	nao_resolver_provas?: boolean;
}
