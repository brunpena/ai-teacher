import { escolasApi } from '#lib/api/escolas.ts';
import { storeToast } from '#store/store-toast.svelte.ts';
import type { ConvidarMembros, ConviteNaLista, ConvitesCriados } from '#tipos/index.ts';
import { useAcao } from './use-acao.svelte.ts';

/** Convites da escola: enviar (um ou lista colada), listar e reenviar (UC-08, RF-11, RF-12). */
export function useConvites(inicial: () => ConviteNaLista[]) {
	let convites = $state<ConviteNaLista[]>(inicial());
	let resultado = $state<ConvitesCriados | null>(null);
	const envio = useAcao<true>();
	const reenvio = useAcao();

	async function recarregar() {
		convites = await escolasApi.listarConvites();
	}

	async function convidar(dados: ConvidarMembros): Promise<boolean> {
		const desfecho = await envio.executar(true, async () => {
			resultado = await escolasApi.convidar(dados);
			await recarregar();
		});
		return desfecho.ok;
	}

	async function reenviar(id: string) {
		const desfecho = await reenvio.executar(id, async () => {
			const enviado = await escolasApi.reenviarConvite(id);
			await recarregar();
			return enviado;
		});
		if (!desfecho.ok) return;
		if (desfecho.valor.enviado) storeToast.sucesso('Convite reenviado.');
		else storeToast.erro('O convite foi renovado, mas o e-mail não saiu. Tente reenviar de novo.');
	}

	return {
		get convites() {
			return convites;
		},
		get enviando() {
			return envio.ocupado !== null;
		},
		get reenviando() {
			return reenvio.ocupado;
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
