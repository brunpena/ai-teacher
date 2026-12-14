import { disciplinasApi } from '#lib/api/disciplinas.ts';
import { mensagemDoErro } from '#lib/formatadores.ts';
import { storeToast } from '#store/store-toast.svelte.ts';
import type {
	Disciplina,
	DisciplinaAtualizar,
	DisciplinaCriada,
	DisciplinaCriar,
	DisciplinaDetalhe
} from '#tipos/index.ts';

/** Lista de disciplinas do admin: criar e arquivar/desarquivar (UC-09, RF-13). */
export function useDisciplinasAdmin(inicial: () => Disciplina[]) {
	let disciplinas = $state<Disciplina[]>(inicial());
	let salvando = $state(false);
	let ocupado = $state<string | null>(null);

	async function recarregar() {
		disciplinas = await disciplinasApi.listar();
	}

	async function criar(dados: DisciplinaCriar): Promise<DisciplinaCriada | null> {
		salvando = true;
		try {
			const criada = await disciplinasApi.criar(dados);
			await recarregar();
			return criada;
		} catch (e) {
			storeToast.erro(mensagemDoErro(e));
			return null;
		} finally {
			salvando = false;
		}
	}

	async function alterarArquivo(id: string, arquivar: boolean) {
		ocupado = id;
		try {
			if (arquivar) await disciplinasApi.arquivar(id);
			else await disciplinasApi.desarquivar(id);
			await recarregar();
			storeToast.sucesso(arquivar ? 'Disciplina arquivada.' : 'Disciplina desarquivada.');
		} catch (e) {
			storeToast.erro(mensagemDoErro(e));
		} finally {
			ocupado = null;
		}
	}

	return {
		get disciplinas() {
			return disciplinas;
		},
		get salvando() {
			return salvando;
		},
		get ocupado() {
			return ocupado;
		},
		criar,
		arquivar: (id: string) => alterarArquivo(id, true),
		desarquivar: (id: string) => alterarArquivo(id, false)
	};
}

/** Detalhe de uma disciplina: editar, arquivar e atribuir ou remover professores (RF-13, RF-14). */
export function useDisciplinaAdmin(inicial: () => DisciplinaDetalhe) {
	let disciplina = $state<DisciplinaDetalhe>(inicial());
	let salvando = $state(false);
	let ocupado = $state(false);

	async function atualizar(dados: DisciplinaAtualizar): Promise<boolean> {
		salvando = true;
		try {
			disciplina = await disciplinasApi.atualizar(disciplina.id, dados);
			storeToast.sucesso('Disciplina atualizada.');
			return true;
		} catch (e) {
			storeToast.erro(mensagemDoErro(e));
			return false;
		} finally {
			salvando = false;
		}
	}

	async function alterarArquivo(arquivar: boolean) {
		ocupado = true;
		try {
			disciplina = arquivar
				? await disciplinasApi.arquivar(disciplina.id)
				: await disciplinasApi.desarquivar(disciplina.id);
			storeToast.sucesso(arquivar ? 'Disciplina arquivada.' : 'Disciplina desarquivada.');
		} catch (e) {
			storeToast.erro(mensagemDoErro(e));
		} finally {
			ocupado = false;
		}
	}

	async function mudarProfessores(
		operacao: () => Promise<DisciplinaDetalhe['professores']>,
		mensagem: string
	): Promise<boolean> {
		ocupado = true;
		try {
			disciplina = { ...disciplina, professores: await operacao() };
			storeToast.sucesso(mensagem);
			return true;
		} catch (e) {
			storeToast.erro(mensagemDoErro(e));
			return false;
		} finally {
			ocupado = false;
		}
	}

	return {
		get disciplina() {
			return disciplina;
		},
		get salvando() {
			return salvando;
		},
		get ocupado() {
			return ocupado;
		},
		atualizar,
		arquivar: () => alterarArquivo(true),
		desarquivar: () => alterarArquivo(false),
		atribuirProfessor: (usuarioId: string) =>
			mudarProfessores(
				() => disciplinasApi.atribuirProfessor(disciplina.id, { usuario_id: usuarioId }),
				'Professor atribuído.'
			),
		removerProfessor: (usuarioId: string) =>
			mudarProfessores(
				() => disciplinasApi.removerProfessor(disciplina.id, usuarioId),
				'Professor removido da disciplina.'
			)
	};
}
