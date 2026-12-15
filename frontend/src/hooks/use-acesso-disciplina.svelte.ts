import { disciplinasApi } from '#lib/api/disciplinas.ts';
import { ErroApi } from '#lib/api-client.ts';
import type { Acesso } from '#tipos/index.ts';
import { storeToast } from '#store/store-toast.svelte.ts';

function mensagem(e: unknown, padrao: string): string {
	return e instanceof ErroApi ? e.mensagem : padrao;
}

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
export function useAcessoDisciplina(disciplinaId: () => string, inicial: Acesso) {
	let acesso = $state<Acesso>(inicial);
	let senhaNova = $state<string | null>(null);
	let gerando = $state(false);
	let alternando = $state(false);
	let erro = $state<string | null>(null);

	/** Sem `senha`, o sistema gera uma. Devolve a mensagem de erro, ou null se deu certo. */
	async function trocarSenha(senha?: string): Promise<string | null> {
		try {
			const { senha_acesso, ...resto } = await disciplinasApi.trocarSenhaAcesso(
				disciplinaId(),
				senha ? { senha } : {}
			);
			senhaNova = senha_acesso;
			acesso = resto;
			return null;
		} catch (e) {
			return mensagem(
				e,
				senha ? 'Não foi possível definir a senha.' : 'Não foi possível gerar a senha.'
			);
		}
	}

	async function gerarSenha() {
		erro = null;
		gerando = true;
		erro = await trocarSenha();
		gerando = false;
	}

	/** Senha escolhida pelo professor (RF-15). O erro volta para o modal mostrar. */
	async function definirSenha(senha: string): Promise<string | null> {
		const falha = await trocarSenha(senha);
		if (!falha) storeToast.sucesso('Senha da disciplina alterada.');
		return falha;
	}

	/** Troca o código de acesso (RF-15). O backend normaliza e confere formato e unicidade. */
	async function alterarCodigo(codigo: string): Promise<string | null> {
		try {
			acesso = await disciplinasApi.atualizarAcesso(disciplinaId(), { codigo_acesso: codigo });
			storeToast.sucesso('Código de acesso alterado.');
			return null;
		} catch (e) {
			return mensagem(e, 'Não foi possível alterar o código.');
		}
	}

	async function definirEntradas(abertas: boolean) {
		erro = null;
		alternando = true;
		try {
			acesso = await disciplinasApi.atualizarAcesso(disciplinaId(), { entradas_abertas: abertas });
			storeToast.sucesso(abertas ? 'Novas entradas abertas.' : 'Novas entradas fechadas.');
		} catch (e) {
			erro = mensagem(e, 'Não foi possível alterar as entradas.');
		} finally {
			alternando = false;
		}
	}

	return {
		get acesso() {
			return acesso;
		},
		get senhaNova() {
			return senhaNova;
		},
		get gerando() {
			return gerando;
		},
		get alternando() {
			return alternando;
		},
		get erro() {
			return erro;
		},
		gerarSenha,
		definirSenha,
		alterarCodigo,
		definirEntradas,
		esconderSenha() {
			senhaNova = null;
		}
	};
}
