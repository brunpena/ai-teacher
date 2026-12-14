// Avisos temporários (toast) mostrados no canto da tela. Modelo em docs/arquitetura/frontend.md.

export type TipoToast = 'sucesso' | 'erro' | 'info';
export type ItemToast = { id: number; tipo: TipoToast; mensagem: string };

const DURACAO_MS = 4000;

class StoreToast {
	itens = $state<ItemToast[]>([]);
	private proximoId = 1;

	mostrar(tipo: TipoToast, mensagem: string) {
		const id = this.proximoId++;
		this.itens.push({ id, tipo, mensagem });
		setTimeout(() => this.fechar(id), DURACAO_MS);
	}

	sucesso(mensagem: string) {
		this.mostrar('sucesso', mensagem);
	}

	erro(mensagem: string) {
		this.mostrar('erro', mensagem);
	}

	info(mensagem: string) {
		this.mostrar('info', mensagem);
	}

	fechar(id: number) {
		this.itens = this.itens.filter((t) => t.id !== id);
	}
}

export const storeToast = new StoreToast();
