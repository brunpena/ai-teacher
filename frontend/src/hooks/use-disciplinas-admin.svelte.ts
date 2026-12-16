import { disciplinasApi } from '#lib/api/disciplinas.ts';
import type {
	Disciplina,
	DisciplinaAtualizar,
	DisciplinaCriada,
	DisciplinaCriar,
	DisciplinaDetalhe
} from '#tipos/index.ts';
import { useAcao } from './use-acao.svelte.ts';

/** Lista de disciplinas do admin: criar e arquivar/desarquivar (UC-09, RF-13). */
export function useDisciplinasAdmin(inicial: () => Disciplina[]) {
	let disciplinas = $state<Disciplina[]>(inicial());
	const criacao = useAcao<true>();
	const arquivamento = useAcao();

	async function recarregar() {
		disciplinas = await disciplinasApi.listar();
	}

	async function criar(dados: DisciplinaCriar): Promise<DisciplinaCriada | null> {
		const desfecho = await criacao.executar(true, async () => {
			const criada = await disciplinasApi.criar(dados);
			await recarregar();
			return criada;
		});
		return desfecho.ok ? desfecho.valor : null;
	}

	async function alterarArquivo(id: string, arquivar: boolean) {
		await arquivamento.executar(
			id,
			async () => {
				if (arquivar) await disciplinasApi.arquivar(id);
				else await disciplinasApi.desarquivar(id);
				await recarregar();
			},
			{ sucesso: arquivar ? 'Disciplina arquivada.' : 'Disciplina desarquivada.' }
		);
	}

	return {
		get disciplinas() {
			return disciplinas;
		},
		get salvando() {
			return criacao.ocupado !== null;
		},
		get ocupado() {
			return arquivamento.ocupado;
		},
		criar,
		arquivar: (id: string) => alterarArquivo(id, true),
		desarquivar: (id: string) => alterarArquivo(id, false)
	};
}

/** Detalhe de uma disciplina: editar, arquivar e atribuir ou remover professores (RF-13, RF-14). */
export function useDisciplinaAdmin(inicial: () => DisciplinaDetalhe) {
	let disciplina = $state<DisciplinaDetalhe>(inicial());
	const edicao = useAcao<true>();
	const operacao = useAcao<true>();

	async function atualizar(dados: DisciplinaAtualizar): Promise<boolean> {
		const desfecho = await edicao.executar(
			true,
			() => disciplinasApi.atualizar(disciplina.id, dados),
			{ sucesso: 'Disciplina atualizada.' }
		);
		if (desfecho.ok) disciplina = desfecho.valor;
		return desfecho.ok;
	}

	async function alterarArquivo(arquivar: boolean) {
		const desfecho = await operacao.executar(
			true,
			() =>
				arquivar
					? disciplinasApi.arquivar(disciplina.id)
					: disciplinasApi.desarquivar(disciplina.id),
			{ sucesso: arquivar ? 'Disciplina arquivada.' : 'Disciplina desarquivada.' }
		);
		if (desfecho.ok) disciplina = desfecho.valor;
	}

	async function mudarProfessores(
		chamada: () => Promise<DisciplinaDetalhe['professores']>,
		sucesso: string
	): Promise<boolean> {
		const desfecho = await operacao.executar(true, chamada, { sucesso });
		if (desfecho.ok) disciplina = { ...disciplina, professores: desfecho.valor };
		return desfecho.ok;
	}

	return {
		get disciplina() {
			return disciplina;
		},
		get salvando() {
			return edicao.ocupado !== null;
		},
		get ocupado() {
			return operacao.ocupado !== null;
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
