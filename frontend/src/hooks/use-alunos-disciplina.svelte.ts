import { disciplinasApi } from '#lib/api/disciplinas.ts';
import type { AlunoDisciplina } from '#tipos/index.ts';
import { useAcao } from './use-acao.svelte.ts';

export type FiltroAlunos = 'ativos' | 'removidos';

/** Lista de alunos da disciplina com remover e readmitir (RF-45). */
export function useAlunosDisciplina(disciplinaId: () => string, inicial: AlunoDisciplina[]) {
	let alunos = $state<AlunoDisciplina[]>(inicial);
	let filtro = $state<FiltroAlunos>('ativos');
	const acao = useAcao();
	let erro = $state<string | null>(null);

	const visiveis = $derived(alunos.filter((a) => a.ativa === (filtro === 'ativos')));
	const totalAtivos = $derived(alunos.filter((a) => a.ativa).length);
	const totalRemovidos = $derived(alunos.length - totalAtivos);

	async function alterar(aluno: AlunoDisciplina, remover: boolean) {
		erro = null;
		const id = disciplinaId();
		const desfecho = await acao.executar(
			aluno.usuario_id,
			() =>
				remover
					? disciplinasApi.removerAluno(id, aluno.usuario_id)
					: disciplinasApi.readmitirAluno(id, aluno.usuario_id),
			{
				sucesso: (novo) =>
					remover ? `${novo.nome} foi removido.` : `${novo.nome} foi readmitido.`,
				padrao: 'Não foi possível concluir a ação.',
				// O erro aparece no Aviso do card, perto da lista, e não num toast
				aoErrar: (mensagem) => (erro = mensagem)
			}
		);
		if (desfecho.ok) {
			const novo = desfecho.valor;
			alunos = alunos.map((a) => (a.usuario_id === novo.usuario_id ? novo : a));
		}
		return desfecho.ok;
	}

	return {
		get alunos() {
			return alunos;
		},
		get visiveis() {
			return visiveis;
		},
		get filtro() {
			return filtro;
		},
		set filtro(v: FiltroAlunos) {
			filtro = v;
		},
		get ocupado() {
			return acao.ocupado;
		},
		get erro() {
			return erro;
		},
		get totalAtivos() {
			return totalAtivos;
		},
		get totalRemovidos() {
			return totalRemovidos;
		},
		remover: (aluno: AlunoDisciplina) => alterar(aluno, true),
		readmitir: (aluno: AlunoDisciplina) => alterar(aluno, false)
	};
}
