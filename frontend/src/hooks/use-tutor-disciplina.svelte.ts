import { disciplinasApi } from '#lib/api/disciplinas.ts';
import { ErroApi } from '#lib/api-client.ts';
import { mensagemDoErro } from '#lib/formatadores.ts';
import type { NivelAjuda, Tutor } from '#tipos/index.ts';
import { storeToast } from '#store/store-toast.svelte.ts';

/** Formulário do tutor da disciplina (UC-12, RF-19, RF-20). Os limites vêm do backend. */
class TutorDisciplina {
	tutor = $state<Tutor>() as Tutor;
	nome = $state('');
	instrucoes = $state('');
	nivelAjuda = $state<NivelAjuda>('guiado');
	naoResolverProvas = $state(true);
	salvando = $state(false);
	erroGeral = $state<string | null>(null);
	erroNome = $state<string | null>(null);
	erroInstrucoes = $state<string | null>(null);

	alterado = $derived(
		this.nome !== this.tutor.nome ||
			this.instrucoes !== this.tutor.instrucoes ||
			this.nivelAjuda !== this.tutor.nivel_ajuda ||
			this.naoResolverProvas !== this.tutor.nao_resolver_provas
	);

	constructor(
		private disciplinaId: () => string,
		inicial: Tutor
	) {
		this.tutor = inicial;
		this.nome = inicial.nome;
		this.instrucoes = inicial.instrucoes;
		this.nivelAjuda = inicial.nivel_ajuda;
		this.naoResolverProvas = inicial.nao_resolver_provas;
	}

	salvar = async () => {
		this.erroGeral = this.erroNome = this.erroInstrucoes = null;
		const nome = this.nome.trim();
		if (nome.length < 2 || nome.length > 80) {
			this.erroNome = 'O nome do tutor deve ter de 2 a 80 caracteres.';
			return;
		}
		this.salvando = true;
		try {
			this.tutor = await disciplinasApi.configurarTutor(this.disciplinaId(), {
				nome,
				instrucoes: this.instrucoes.trim(),
				nivel_ajuda: this.nivelAjuda,
				nao_resolver_provas: this.naoResolverProvas
			});
			this.nome = this.tutor.nome;
			this.instrucoes = this.tutor.instrucoes;
			storeToast.sucesso('Tutor salvo. Vale a partir da próxima mensagem dos alunos.');
		} catch (e) {
			const mensagem = mensagemDoErro(e, 'Não foi possível salvar o tutor.');
			// O erro de tamanho das instruções vai para o campo; o resto, para o topo
			if (e instanceof ErroApi && e.codigo === 'INSTRUCOES_LONGAS') this.erroInstrucoes = mensagem;
			else this.erroGeral = mensagem;
		} finally {
			this.salvando = false;
		}
	};
}

export const useTutorDisciplina = (disciplinaId: () => string, inicial: Tutor) =>
	new TutorDisciplina(disciplinaId, inicial);
