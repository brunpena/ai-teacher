import { escolasApi } from '#lib/api/escolas.ts';
import { executar } from '#lib/executar.ts';
import { storeToast } from '#store/store-toast.svelte.ts';
import type { ConvidarMembros, ConviteNaLista, ConvitesCriados } from '#tipos/index.ts';

/** Convites da escola: enviar (um ou lista colada), listar e reenviar (UC-08, RF-11, RF-12). */
class Convites {
	convites = $state<ConviteNaLista[]>([]);
	enviando = $state(false);
	/** Id do convite sendo reenviado. */
	reenviando = $state<string | null>(null);
	resultado = $state<ConvitesCriados | null>(null);

	constructor(inicial: ConviteNaLista[]) {
		this.convites = inicial;
	}

	private async recarregar() {
		this.convites = await escolasApi.listarConvites();
	}

	convidar = async (dados: ConvidarMembros): Promise<boolean> => {
		this.enviando = true;
		const ok = await executar(async () => {
			this.resultado = await escolasApi.convidar(dados);
			await this.recarregar();
		});
		this.enviando = false;
		return ok;
	};

	reenviar = async (id: string) => {
		this.reenviando = id;
		await executar(async () => {
			const { enviado, expira_em } = await escolasApi.reenviarConvite(id);
			// O reenvio renova o prazo: o convite volta a pendente, sem buscar a lista de novo
			this.convites = this.convites.map((c) =>
				c.id === id ? { ...c, expira_em, status: 'pendente' } : c
			);
			if (enviado) storeToast.sucesso('Convite reenviado.');
			else
				storeToast.erro('O convite foi renovado, mas o e-mail não saiu. Tente reenviar de novo.');
		});
		this.reenviando = null;
	};

	limparResultado = () => {
		this.resultado = null;
	};
}

export const useConvites = (inicial: () => ConviteNaLista[]) => new Convites(inicial());
