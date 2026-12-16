import { mensagemDoErro } from '#lib/api-client.ts';
import { storeToast } from '#store/store-toast.svelte.ts';

export type Desfecho<T> = { ok: true; valor: T } | { ok: false; mensagem: string };

export interface OpcoesAcao<T> {
	/** Toast de sucesso; com função, monta a mensagem a partir do que a API devolveu. */
	sucesso?: string | ((valor: T) => string);
	/** Mensagem quando o erro não veio da API (ver `mensagemDoErro`). */
	padrao?: string;
	/** Mostra o erro em outro lugar (ex.: um `Aviso` na tela). Sem ela, o erro vai num toast. */
	aoErrar?: (mensagem: string) => void;
}

/**
 * Uma ação disparada pela tela (salvar, desativar, reenviar...) com o estado de "ocupado",
 * o toast de sucesso e o tratamento de erro num lugar só. `ocupado` guarda a chave da ação em
 * andamento (o id da linha, ou `true` para uma ação única), para o botão certo mostrar o
 * carregando e os outros ficarem desabilitados.
 *
 * ```ts
 * const acao = useAcao();
 * await acao.executar(id, () => escolasApi.desativarMembro(id), { sucesso: 'Membro desativado.' });
 * ```
 */
export function useAcao<C = string>() {
	let ocupado = $state<C | null>(null);

	async function executar<T>(
		chave: C,
		acao: () => Promise<T>,
		{ sucesso, padrao, aoErrar }: OpcoesAcao<T> = {}
	): Promise<Desfecho<T>> {
		ocupado = chave;
		try {
			const valor = await acao();
			if (sucesso) storeToast.sucesso(typeof sucesso === 'function' ? sucesso(valor) : sucesso);
			return { ok: true, valor };
		} catch (e) {
			const mensagem = mensagemDoErro(e, padrao);
			if (aoErrar) aoErrar(mensagem);
			else storeToast.erro(mensagem);
			return { ok: false, mensagem };
		} finally {
			ocupado = null;
		}
	}

	return {
		/** Chave da ação em andamento, ou `null`. */
		get ocupado() {
			return ocupado;
		},
		executar
	};
}
