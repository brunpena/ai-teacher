import { disciplinasApi } from '#lib/api/disciplinas.ts';
import { ErroApi } from '#lib/api-client.ts';
import type { AlunoDisciplina } from '#tipos/index.ts';
import { storeToast } from '#store/store-toast.svelte.ts';

export type FiltroAlunos = 'ativos' | 'removidos';

/** Lista de alunos da disciplina com remover e readmitir (RF-45). */
export function useAlunosDisciplina(disciplinaId: () => string, inicial: AlunoDisciplina[]) {
	let alunos = $state<AlunoDisciplina[]>(inicial);
	let filtro = $state<FiltroAlunos>('ativos');
	let ocupado = $state<string | null>(null);
	let erro = $state<string | null>(null);

	const visiveis = $derived(alunos.filter((a) => a.ativa === (filtro === 'ativos')));
	const totalAtivos = $derived(alunos.filter((a) => a.ativa).length);
	const totalRemovidos = $derived(alunos.length - totalAtivos);

	async function alterar(aluno: AlunoDisciplina, remover: boolean) {
		erro = null;
		ocupado = aluno.usuario_id;
		try {
			const id = disciplinaId();
			const novo = remover
				? await disciplinasApi.removerAluno(id, aluno.usuario_id)
				: await disciplinasApi.readmitirAluno(id, aluno.usuario_id);
			alunos = alunos.map((a) => (a.usuario_id === novo.usuario_id ? novo : a));
			storeToast.sucesso(remover ? `${novo.nome} foi removido.` : `${novo.nome} foi readmitido.`);
			return true;
		} catch (e) {
			erro = e instanceof ErroApi ? e.mensagem : 'Não foi possível concluir a ação.';
			return false;
		} finally {
			ocupado = null;
		}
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
			return ocupado;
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
