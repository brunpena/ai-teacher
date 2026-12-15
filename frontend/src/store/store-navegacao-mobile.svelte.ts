// Estado da navegação mobile (docs/design/MOBILE.md): a gaveta lateral aberta ou fechada,
// o título da barra superior e o que a página atual empresta à barra e à gaveta.
import type { Snippet } from 'svelte';

interface Registro {
	/** Seção extra da gaveta, abaixo dos itens de navegação (ex.: conversas do chat). */
	secao?: Snippet;
	/** Botão da direita da barra superior (ex.: nova conversa). */
	acao?: Snippet;
}

class StoreNavegacaoMobile {
	gavetaAberta = $state(false);
	/** Título da página, mostrado no centro da barra. */
	titulo = $state<string | null>(null);
	/** Título sempre visível na barra (senão aparece só depois de rolar o cabeçalho). */
	tituloFixo = $state(false);
	secao = $state.raw<Snippet | null>(null);
	acao = $state.raw<Snippet | null>(null);

	abrir() {
		this.gavetaAberta = true;
	}

	fechar() {
		this.gavetaAberta = false;
	}

	/** A página empresta seção e ação; a função devolvida as remove (use no retorno do `$effect`). */
	registrar({ secao, acao }: Registro): () => void {
		if (secao) this.secao = secao;
		if (acao) this.acao = acao;
		return () => {
			if (secao && this.secao === secao) this.secao = null;
			if (acao && this.acao === acao) this.acao = null;
		};
	}
}

export const storeNavegacaoMobile = new StoreNavegacaoMobile();
