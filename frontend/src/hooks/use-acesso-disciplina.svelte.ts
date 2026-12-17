import { disciplinasApi } from '#lib/api/disciplinas.ts';
import { storeToast } from '#store/store-toast.svelte.ts';
import type { Acesso } from '#tipos/index.ts';
import { useAcao } from './use-acao.svelte.ts';

/** Copia texto e avisa por toast. Só roda no navegador. */
export async function copiarTexto(texto: string, rotulo: string) {
	try {
		await navigator.clipboard.writeText(texto);
		storeToast.sucesso(
			`${rotulo} ${rotulo.toLowerCase().startsWith('senha') ? 'copiada' : 'copiado'}.`
		);
	} catch {
		storeToast.erro('Não foi possível copiar. Selecione e copie manualmente.');
	}
}

/**
 * Código, senha e entradas da disciplina (UC-10, RF-15, RN-16).
 * A senha em texto fica só em `senhaNova`, na memória, depois de gerada ou definida; nunca é recarregada.
 */
class AcessoDisciplina {
	acesso = $state<Acesso>() as Acesso;
	senhaNova = $state<string | null>(null);
	gerando = $state(false);
	alternando = $state(false);
	erro = $state<string | null>(null);
	private acao = useAcao<true>();

	constructor(
		private disciplinaId: () => string,
		inicial: Acesso
	) {
		this.acesso = inicial;
	}

	/**
	 * Roda a ação e devolve a mensagem de erro, ou null se deu certo: os modais mostram o
	 * erro no próprio campo, e os botões do card mostram em `erro`.
	 */
	private async tentar(
		acao: () => Promise<unknown>,
		padrao: string,
		sucesso?: string
	): Promise<string | null> {
		// aoErrar vazio: o erro volta para quem chamou, em vez de ir para um toast
		const desfecho = await this.acao.executar(true, acao, { sucesso, padrao, aoErrar: () => {} });
		return desfecho.ok ? null : desfecho.mensagem;
	}

	/** Sem `senha`, o sistema gera uma. */
	private trocarSenha(senha?: string, sucesso?: string) {
		return this.tentar(
			async () => {
				const { senha_acesso, ...resto } = await disciplinasApi.trocarSenhaAcesso(
					this.disciplinaId(),
					senha ? { senha } : {}
				);
				this.senhaNova = senha_acesso;
				this.acesso = resto;
			},
			senha ? 'Não foi possível definir a senha.' : 'Não foi possível gerar a senha.',
			sucesso
		);
	}

	gerarSenha = async () => {
		this.erro = null;
		this.gerando = true;
		this.erro = await this.trocarSenha();
		this.gerando = false;
	};

	/** Senha escolhida pelo professor (RF-15). O erro volta para o modal mostrar. */
	definirSenha = (senha: string) => this.trocarSenha(senha, 'Senha da disciplina alterada.');

	/** Troca o código de acesso (RF-15). O backend normaliza e confere formato e unicidade. */
	alterarCodigo = (codigo: string) =>
		this.tentar(
			async () =>
				(this.acesso = await disciplinasApi.atualizarAcesso(this.disciplinaId(), {
					codigo_acesso: codigo
				})),
			'Não foi possível alterar o código.',
			'Código de acesso alterado.'
		);

	definirEntradas = async (abertas: boolean) => {
		this.erro = null;
		this.alternando = true;
		this.erro = await this.tentar(
			async () =>
				(this.acesso = await disciplinasApi.atualizarAcesso(this.disciplinaId(), {
					entradas_abertas: abertas
				})),
			'Não foi possível alterar as entradas.',
			abertas ? 'Novas entradas abertas.' : 'Novas entradas fechadas.'
		);
		this.alternando = false;
	};

	esconderSenha = () => {
		this.senhaNova = null;
	};
}

export const useAcessoDisciplina = (disciplinaId: () => string, inicial: Acesso) =>
	new AcessoDisciplina(disciplinaId, inicial);
