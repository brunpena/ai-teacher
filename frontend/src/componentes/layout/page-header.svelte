<script lang="ts">
	import type { Snippet } from 'svelte';
	import { storeNavegacaoMobile as nav } from '#store/store-navegacao-mobile.svelte.ts';

	/**
	 * Cabeçalho da página (DESIGN.md, seção 7): título em Jost Bold + subtítulo à esquerda
	 * e um espaço de ações (busca, botões) à direita. Define também o `<title>` da aba e o
	 * título da barra superior do mobile, que aparece depois de rolar este cabeçalho.
	 * - `compacto`: no mobile o cabeçalho some (fica só para leitores de tela) e o título vai
	 *   fixo para a barra. Usado no chat, que ocupa a tela inteira (MOBILE.md, seção 4).
	 */
	let {
		titulo,
		subtitulo = null,
		compacto = false,
		acoes
	}: { titulo: string; subtitulo?: string | null; compacto?: boolean; acoes?: Snippet } = $props();

	$effect(() => {
		nav.titulo = titulo;
		nav.tituloFixo = compacto;
		return () => {
			if (nav.titulo === titulo) nav.titulo = null;
			nav.tituloFixo = false;
		};
	});
</script>

<svelte:head>
	<title>{titulo} · aivo</title>
</svelte:head>

<header class={['flex flex-wrap items-start justify-between gap-4', compacto && 'max-md:sr-only']}>
	<div class="min-w-0">
		<h1
			class="font-display text-[26px] leading-tight font-bold tracking-[-0.02em] md:text-[30px] lg:text-[32px]"
		>
			{titulo}
		</h1>
		{#if subtitulo}
			<p class="mt-1 text-sm text-ink-2">{subtitulo}</p>
		{/if}
	</div>
	{#if acoes}
		<div class="flex flex-wrap items-center gap-2">{@render acoes()}</div>
	{/if}
</header>
