import { disciplinasApi } from '#lib/api/disciplinas.ts';
import { ErroApi } from '#lib/api-client.ts';
import type { NivelAjuda, Tutor } from '#tipos/index.ts';
import { storeToast } from '#store/store-toast.svelte.ts';

/** Formulário do tutor da disciplina (UC-12, RF-19, RF-20). Os limites vêm do backend. */
export function useTutorDisciplina(disciplinaId: () => string, inicial: Tutor) {
	let tutor = $state<Tutor>(inicial);
	let nome = $state(inicial.nome);
	let instrucoes = $state(inicial.instrucoes);
	let nivelAjuda = $state<NivelAjuda>(inicial.nivel_ajuda);
	let naoResolverProvas = $state(inicial.nao_resolver_provas);
	let salvando = $state(false);
	let erroGeral = $state<string | null>(null);
	let erroNome = $state<string | null>(null);
	let erroInstrucoes = $state<string | null>(null);

	const alterado = $derived(
		nome !== tutor.nome ||
			instrucoes !== tutor.instrucoes ||
			nivelAjuda !== tutor.nivel_ajuda ||
			naoResolverProvas !== tutor.nao_resolver_provas
	);

	function limparErros() {
		erroGeral = erroNome = erroInstrucoes = null;
	}

	async function salvar() {
		limparErros();
		const nomeLimpo = nome.trim();
		if (nomeLimpo.length < 2 || nomeLimpo.length > 80) {
			erroNome = 'O nome do tutor deve ter de 2 a 80 caracteres.';
			return;
		}
		salvando = true;
		try {
			tutor = await disciplinasApi.configurarTutor(disciplinaId(), {
				nome: nomeLimpo,
				instrucoes: instrucoes.trim(),
				nivel_ajuda: nivelAjuda,
				nao_resolver_provas: naoResolverProvas
			});
			nome = tutor.nome;
			instrucoes = tutor.instrucoes;
			storeToast.sucesso('Tutor salvo. Vale a partir da próxima mensagem dos alunos.');
		} catch (e) {
			const erro = e instanceof ErroApi ? e : null;
			const mensagem = erro?.mensagem ?? 'Não foi possível salvar o tutor.';
			if (erro?.codigo === 'INSTRUCOES_LONGAS') erroInstrucoes = mensagem;
			else erroGeral = mensagem;
		} finally {
			salvando = false;
		}
	}

	return {
		get tutor() {
			return tutor;
		},
		get nome() {
			return nome;
		},
		set nome(v: string) {
			nome = v;
		},
		get instrucoes() {
			return instrucoes;
		},
		set instrucoes(v: string) {
			instrucoes = v;
		},
		get nivelAjuda() {
			return nivelAjuda;
		},
		set nivelAjuda(v: NivelAjuda) {
			nivelAjuda = v;
		},
		get naoResolverProvas() {
			return naoResolverProvas;
		},
		set naoResolverProvas(v: boolean) {
			naoResolverProvas = v;
		},
		get salvando() {
			return salvando;
		},
		get alterado() {
			return alterado;
		},
		get erroGeral() {
			return erroGeral;
		},
		get erroNome() {
			return erroNome;
		},
		get erroInstrucoes() {
			return erroInstrucoes;
		},
		salvar
	};
}
