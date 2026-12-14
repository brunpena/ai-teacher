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
		storeToast.sucesso(`${rotulo} copiado.`);
	} catch {
		storeToast.erro('Não foi possível copiar. Selecione e copie manualmente.');
	}
}

/**
 * Código, senha e entradas da disciplina (UC-10, RF-15, RN-16).
 * A senha em texto fica só em `senhaNova`, na memória, depois de gerada; nunca é recarregada.
 */
export function useAcessoDisciplina(disciplinaId: () => string, inicial: Acesso) {
	let acesso = $state<Acesso>(inicial);
	let senhaNova = $state<string | null>(null);
	let gerando = $state(false);
	let alternando = $state(false);
	let erro = $state<string | null>(null);

	async function gerarSenha() {
		erro = null;
		gerando = true;
		try {
			const r = await disciplinasApi.trocarSenhaAcesso(disciplinaId());
			senhaNova = r.senha_acesso;
			acesso = {
				codigo_acesso: r.codigo_acesso,
				entradas_abertas: r.entradas_abertas,
				senha_definida: r.senha_definida
			};
		} catch (e) {
			erro = mensagem(e, 'Não foi possível gerar a senha.');
		} finally {
			gerando = false;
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
		definirEntradas,
		esconderSenha() {
			senhaNova = null;
		}
	};
}
