<script lang="ts">
	import type { Snippet } from 'svelte';
	import CabecalhoCard from './cabecalho-card.svelte';
	import Card from './card.svelte';

	/**
	 * Card de lista (DESIGN.md, seção 7): título, "Ver tudo" em pílula `muted` e linhas
	 * (`LinhaLista`) de 56px separadas por divisor `line`, sem zebra.
	 */
	let {
		titulo = null,
		subtitulo = null,
		verTudoHref = null,
		verTudoRotulo = 'Ver tudo',
		class: classe = '',
		children
	}: {
		titulo?: string | null;
		subtitulo?: string | null;
		verTudoHref?: string | null;
		verTudoRotulo?: string;
		class?: string;
		children: Snippet;
	} = $props();
</script>

<Card semPadding class={classe}>
	{#if titulo}
		<CabecalhoCard
			{titulo}
			{subtitulo}
			nivel={3}
			class="flex-nowrap px-4 pt-4 pb-3 sm:px-6 sm:pt-6"
		>
			{#snippet acoes()}
				{#if verTudoHref}
					<a
						href={verTudoHref}
						class="relative shrink-0 rounded-full bg-muted px-3.5 py-1.5 text-xs font-medium whitespace-nowrap text-ink-2 transition-colors duration-150 ease-out after:absolute after:-inset-2 after:rounded-full hover:bg-line hover:text-ink focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none"
					>
						{verTudoRotulo}
					</a>
				{/if}
			{/snippet}
		</CabecalhoCard>
	{/if}
	<ul class="divide-y divide-line px-4 pb-2 sm:px-6">
		{@render children()}
	</ul>
</Card>
