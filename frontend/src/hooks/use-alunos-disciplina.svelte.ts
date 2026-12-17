import { disciplinasApi } from '#lib/api/disciplinas.ts';
import { executar } from '#lib/executar.ts';
import type { AlunoDisciplina } from '#tipos/index.ts';

export type FiltroAlunos = 'ativos' | 'removidos';

/** Lista de alunos da disciplina com remover e readmitir (RF-45). */
class AlunosDisciplina {
	alunos = $state<AlunoDisciplina[]>([]);
	filtro = $state<FiltroAlunos>('ativos');
	/** Id do aluno com ação em andamento. */
	ocupado = $state<string | null>(null);
	erro = $state<string | null>(null);

	visiveis = $derived(this.alunos.filter((a) => a.ativa === (this.filtro === 'ativos')));
	totalAtivos = $derived(this.alunos.filter((a) => a.ativa).length);
	totalRemovidos = $derived(this.alunos.length - this.totalAtivos);

	constructor(
		private disciplinaId: () => string,
		inicial: AlunoDisciplina[]
	) {
		this.alunos = inicial;
	}

	private async alterar(aluno: AlunoDisciplina, remover: boolean): Promise<boolean> {
		this.erro = null;
		this.ocupado = aluno.usuario_id;
		const id = this.disciplinaId();
		const ok = await executar(
			async () => {
				const novo = remover
					? await disciplinasApi.removerAluno(id, aluno.usuario_id)
					: await disciplinasApi.readmitirAluno(id, aluno.usuario_id);
				this.alunos = this.alunos.map((a) => (a.usuario_id === novo.usuario_id ? novo : a));
			},
			{
				sucesso: remover ? `${aluno.nome} foi removido.` : `${aluno.nome} foi readmitido.`,
				padrao: 'Não foi possível concluir a ação.',
				aoFalhar: (m) => (this.erro = m)
			}
		);
		this.ocupado = null;
		return ok;
	}

	remover = (aluno: AlunoDisciplina) => this.alterar(aluno, true);
	readmitir = (aluno: AlunoDisciplina) => this.alterar(aluno, false);
}

export const useAlunosDisciplina = (disciplinaId: () => string, inicial: AlunoDisciplina[]) =>
	new AlunosDisciplina(disciplinaId, inicial);
