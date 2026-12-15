<script lang="ts">
	import { storeNavegacaoMobile as nav } from '#store/store-navegacao-mobile.svelte.ts';
	import BotaoMenu from './botao-menu.svelte';

	/**
	 * Barra superior do mobile (docs/design/MOBILE.md, seção 2.1): flutua sobre o conteúdo com
	 * fundo desfocado. Bolinha do menu à esquerda, título da página no centro e a ação da
	 * página à direita. Do `md` para cima não aparece (lá fica o IconRail).
	 * - `demonstracao`: sem posição fixa e visível em qualquer largura (rota /design).
	 */
	let { idGaveta, demonstracao = false }: { idGaveta: string; demonstracao?: boolean } = $props();

	let rolagem = $state(0);
	const tituloVisivel = $derived(nav.tituloFixo || rolagem > 72);
</script>

<svelte:window bind:scrollY={rolagem} />

<header
	class={[
		'bg-canvas/80 backdrop-blur-md',
		demonstracao
			? 'rounded-card'
			: 'fixed inset-x-0 top-0 z-40 pt-[env(safe-area-inset-top)] md:hidden',
		'border-b transition-colors duration-200 ease-out',
		rolagem > 8 && !demonstracao ? 'border-line' : 'border-transparent'
	]}
>
	<div class="mx-auto flex h-14 max-w-[680px] items-center gap-3 px-3">
		<BotaoMenu aberta={nav.gavetaAberta} controla={idGaveta} onclick={() => nav.abrir()} />
		<p
			aria-hidden={!tituloVisivel}
			class={[
				'min-w-0 flex-1 truncate text-center font-display text-[15px] font-semibold text-ink',
				'transition-opacity duration-200 ease-out',
				tituloVisivel ? 'opacity-100' : 'opacity-0'
			]}
		>
			{nav.titulo ?? ''}
		</p>
		<div class="grid size-11 shrink-0 place-items-center">
			{#if nav.acao}{@render nav.acao()}{/if}
		</div>
	</div>
</header>
