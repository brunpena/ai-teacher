<script lang="ts">
	import type { Snippet } from 'svelte';
	import { cn } from '#lib/classes.ts';

	/**
	 * Cabeçalho de card (DESIGN.md, seção 4): título de 15px e subtítulo `ink-2` de 12px, com as
	 * ações do card à direita (filtro, badge, botão), que descem para baixo quando não cabem.
	 * - `nivel`: 2 para um card solto na página, 3 para um card dentro de uma seção com título.
	 * - `subtituloAoVivo`: o subtítulo muda com o resultado de uma ação e o leitor de tela o anuncia.
	 */
	let {
		titulo,
		subtitulo = null,
		nivel = 2,
		subtituloAoVivo = false,
		idTitulo = undefined,
		class: classe = '',
		acoes
	}: {
		titulo: string;
		subtitulo?: string | null;
		nivel?: 2 | 3;
		subtituloAoVivo?: boolean;
		/** Para o card apontar o título com `aria-labelledby`. */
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
			<!-- Ao vivo, o resumo traz contagens que mudam: números com largura fixa -->
			<p
				class={['mt-0.5 text-xs text-ink-2', subtituloAoVivo && 'tabular-nums']}
				role={subtituloAoVivo ? 'status' : undefined}
			>
				{subtitulo}
			</p>
		{/if}
	</div>
	{#if acoes}{@render acoes()}{/if}
</header>
