<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import type { Snippet } from 'svelte';

	/**
	 * Título de card (DESIGN.md, seção 4: 15px, semibold, `ink`) com subtítulo opcional e
	 * ações à direita, que descem para baixo do título quando falta espaço.
	 */
	let {
		titulo,
		subtitulo = null,
		nivel = 2,
		idTitulo = undefined,
		class: classe = '',
		acoes
	}: {
		titulo: string;
		subtitulo?: string | null;
		/** Nível do título na página: h2 num card solto, h3 dentro de uma seção. */
		nivel?: 2 | 3;
		idTitulo?: string;
		class?: string;
		acoes?: Snippet;
	} = $props();
</script>

<header class={cn('flex flex-wrap items-start justify-between gap-3', classe)}>
	<div class="min-w-0">
		<svelte:element this={`h${nivel}`} id={idTitulo} class="text-[15px] font-semibold text-ink">
			{titulo}
		</svelte:element>
		{#if subtitulo}
			<p class="mt-0.5 text-xs text-ink-2 tabular-nums">{subtitulo}</p>
		{/if}
	</div>
	{@render acoes?.()}
</header>
