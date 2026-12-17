import { disciplinasApi } from '#lib/api/disciplinas.ts';
import { executar } from '#lib/executar.ts';
import type {
	Disciplina,
	DisciplinaAtualizar,
	DisciplinaCriada,
	DisciplinaCriar,
	DisciplinaDetalhe
} from '#tipos/index.ts';

const avisoArquivo = (arquivar: boolean) =>
	arquivar ? 'Disciplina arquivada.' : 'Disciplina desarquivada.';

/** Lista de disciplinas do admin: criar e arquivar/desarquivar (UC-09, RF-13). */
class DisciplinasAdmin {
	disciplinas = $state<Disciplina[]>([]);
	salvando = $state(false);
	/** Id da disciplina sendo arquivada ou desarquivada. */
	ocupado = $state<string | null>(null);

	constructor(inicial: Disciplina[]) {
		this.disciplinas = inicial;
	}

	/** A API devolve a disciplina criada ou alterada: a lista muda aqui, sem buscar tudo de novo. */
	private colocar(disciplina: Disciplina) {
		this.disciplinas = [...this.disciplinas.filter((d) => d.id !== disciplina.id), disciplina].sort(
			(a, b) =>
				a.nome.localeCompare(b.nome, 'pt-BR', { sensitivity: 'base' }) ||
				(a.periodo ?? '').localeCompare(b.periodo ?? '', 'pt-BR')
		);
	}

	criar = async (dados: DisciplinaCriar): Promise<DisciplinaCriada | null> => {
		this.salvando = true;
		let criada: DisciplinaCriada | null = null;
		await executar(async () => {
			const nova = await disciplinasApi.criar(dados);
			criada = nova;
			// A senha de acesso só aparece no aviso de criação: não fica na lista
			const linha: Disciplina & { senha_acesso?: string } = { ...nova };
			delete linha.senha_acesso;
			this.colocar(linha);
		});
		this.salvando = false;
		return criada;
	};

	private async alterarArquivo(id: string, arquivar: boolean) {
		this.ocupado = id;
		await executar(
			async () => {
				this.colocar(
					await (arquivar ? disciplinasApi.arquivar(id) : disciplinasApi.desarquivar(id))
				);
			},
			{ sucesso: avisoArquivo(arquivar) }
		);
		this.ocupado = null;
	}

	arquivar = (id: string) => this.alterarArquivo(id, true);
	desarquivar = (id: string) => this.alterarArquivo(id, false);
}

export const useDisciplinasAdmin = (inicial: () => Disciplina[]) => new DisciplinasAdmin(inicial());

/** Detalhe de uma disciplina: editar, arquivar e atribuir ou remover professores (RF-13, RF-14). */
class DisciplinaAdmin {
	disciplina = $state<DisciplinaDetalhe>() as DisciplinaDetalhe;
	salvando = $state(false);
	ocupado = $state(false);

	constructor(inicial: DisciplinaDetalhe) {
		this.disciplina = inicial;
	}

	atualizar = async (dados: DisciplinaAtualizar): Promise<boolean> => {
		this.salvando = true;
		const ok = await executar(
			async () => (this.disciplina = await disciplinasApi.atualizar(this.disciplina.id, dados)),
			{ sucesso: 'Disciplina atualizada.' }
		);
		this.salvando = false;
		return ok;
	};

	/** Ações que trocam o detalhe inteiro ou parte dele, com o "ocupado" ligado. */
	private async mudar(acao: () => Promise<unknown>, sucesso: string): Promise<boolean> {
		this.ocupado = true;
		const ok = await executar(acao, { sucesso });
		this.ocupado = false;
		return ok;
	}

	private alterarArquivo = (arquivar: boolean) =>
		this.mudar(async () => {
			const id = this.disciplina.id;
			this.disciplina = await (arquivar
				? disciplinasApi.arquivar(id)
				: disciplinasApi.desarquivar(id));
		}, avisoArquivo(arquivar));

	private mudarProfessores = (
		operacao: () => Promise<DisciplinaDetalhe['professores']>,
		sucesso: string
	) =>
		this.mudar(async () => {
			this.disciplina = { ...this.disciplina, professores: await operacao() };
		}, sucesso);

	arquivar = () => this.alterarArquivo(true);
	desarquivar = () => this.alterarArquivo(false);
	atribuirProfessor = (usuarioId: string) =>
		this.mudarProfessores(
			() => disciplinasApi.atribuirProfessor(this.disciplina.id, { usuario_id: usuarioId }),
			'Professor atribuído.'
		);
	removerProfessor = (usuarioId: string) =>
		this.mudarProfessores(
			() => disciplinasApi.removerProfessor(this.disciplina.id, usuarioId),
			'Professor removido da disciplina.'
		);
}

export const useDisciplinaAdmin = (inicial: () => DisciplinaDetalhe) =>
	new DisciplinaAdmin(inicial());
