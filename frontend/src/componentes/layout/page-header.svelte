<script lang="ts">
	import type { Snippet } from 'svelte';

	/**
	 * Cabeçalho da página (DESIGN.md, seção 7): título em Jost Bold + subtítulo à esquerda
	 * e um espaço de ações (busca, botões) à direita. Define também o `<title>` da aba.
	 */
	let {
		titulo,
		subtitulo = null,
		acoes
	}: { titulo: string; subtitulo?: string | null; acoes?: Snippet } = $props();
</script>

<svelte:head>
	<title>{titulo} · aivo</title>
</svelte:head>

<header class="flex flex-wrap items-start justify-between gap-4">
	<div class="min-w-0">
		<h1 class="font-display text-[30px] leading-tight font-bold tracking-[-0.02em] sm:text-[32px]">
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
