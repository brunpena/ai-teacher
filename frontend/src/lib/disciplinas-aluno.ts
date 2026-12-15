import type { DisciplinaDetalhe } from '#tipos/index.ts';

/**
 * Por que o aluno não pode mandar pergunta nesta disciplina, ou `null` se pode.
 * RN-11: arquivada é só leitura · RN-10: tutor só com material pronto.
 */
export function bloqueioDoChat(disciplina: DisciplinaDetalhe): string | null {
	if (disciplina.arquivada) {
		return 'Esta disciplina foi arquivada: você pode ler as conversas, mas não enviar perguntas.';
	}
	if (!disciplina.tutor_liberado) {
		return 'O tutor ainda não foi liberado: o professor precisa publicar o material da disciplina.';
	}
	return null;
}
