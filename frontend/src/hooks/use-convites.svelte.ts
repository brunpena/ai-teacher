import { escolasApi } from '#lib/api/escolas.ts';
import { mensagemDoErro } from '#lib/formatadores.ts';
import { storeToast } from '#store/store-toast.svelte.ts';
import type { ConvidarMembros, ConviteNaLista, ConvitesCriados } from '#tipos/index.ts';

/** Convites da escola: enviar (um ou lista colada), listar e reenviar (UC-08, RF-11, RF-12). */
export function useConvites(inicial: () => ConviteNaLista[]) {
	let convites = $state<ConviteNaLista[]>(inicial());
	let enviando = $state(false);
	let reenviando = $state<string | null>(null);
	let resultado = $state<ConvitesCriados | null>(null);

	async function recarregar() {
		convites = await escolasApi.listarConvites();
	}

	async function convidar(dados: ConvidarMembros): Promise<boolean> {
		enviando = true;
		try {
			resultado = await escolasApi.convidar(dados);
			await recarregar();
			return true;
		} catch (e) {
			storeToast.erro(mensagemDoErro(e));
			return false;
		} finally {
			enviando = false;
		}
	}

	async function reenviar(id: string) {
		reenviando = id;
		try {
			const enviado = await escolasApi.reenviarConvite(id);
			await recarregar();
			if (enviado.enviado) storeToast.sucesso('Convite reenviado.');
			else
				storeToast.erro('O convite foi renovado, mas o e-mail não saiu. Tente reenviar de novo.');
		} catch (e) {
			storeToast.erro(mensagemDoErro(e));
		} finally {
			reenviando = null;
		}
	}

	return {
		get convites() {
			return convites;
		},
		get enviando() {
			return enviando;
		},
		get reenviando() {
			return reenviando;
		},
		get resultado() {
			return resultado;
		},
		limparResultado() {
			resultado = null;
		},
		convidar,
		reenviar
	};
}
