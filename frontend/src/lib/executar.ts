import { mensagemDoErro } from '#lib/formatadores.ts';
import { storeToast } from '#store/store-toast.svelte.ts';

interface OpcoesExecutar {
	/** Toast de sucesso. */
	sucesso?: string;
	/** Mensagem quando o erro não veio da API com texto próprio. */
	padrao?: string;
	/** Onde mostrar o erro. Padrão: toast de erro. */
	aoFalhar?: (mensagem: string) => void;
}

/**
 * Roda uma ação contra a API do jeito que os hooks repetiam: avisa o sucesso por toast e
 * mostra o erro (toast, ou `aoFalhar`). Devolve se deu certo; quem chama cuida do "ocupado".
 */
export async function executar(
	acao: () => Promise<unknown>,
	{ sucesso, padrao, aoFalhar = (m) => storeToast.erro(m) }: OpcoesExecutar = {}
): Promise<boolean> {
	try {
		await acao();
		if (sucesso) storeToast.sucesso(sucesso);
		return true;
	} catch (e) {
		aoFalhar(mensagemDoErro(e, padrao));
		return false;
	}
}
