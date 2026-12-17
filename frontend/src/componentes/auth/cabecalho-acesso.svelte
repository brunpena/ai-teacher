<script lang="ts">
	import type { Snippet } from 'svelte';
	import { Icone } from '#componentes/ui/index.ts';

	/**
	 * Topo do card das telas de acesso: selo opcional (escola, papel), ícone opcional,
	 * título em Jost Bold e a descrição. O ícone de sucesso usa `accent-soft` (e não lime
	 * cheio) porque o CTA do card já é o acento forte (DESIGN.md: um acento forte por card).
	 */
	let {
		titulo,
		selo = null,
		tomSelo = 'primary',
		icone = null,
		children
	}: {
		titulo: string;
		selo?: string | null;
		tomSelo?: 'primary' | 'neutra';
		icone?: 'sucesso' | 'marca' | null;
		/** Descrição abaixo do título. */
		children?: Snippet;
	} = $props();
</script>

<div class="mb-6 flex flex-col items-start sm:mb-7">
	{#if selo}
		<span
			class={[
				'mb-4 inline-flex max-w-full rounded-full px-3 py-1 text-xs font-medium [overflow-wrap:anywhere]',
				tomSelo === 'primary' ? 'bg-primary-soft text-primary-soft-ink' : 'bg-muted text-ink-2'
			]}
		>
			{selo}
		</span>
	{/if}
	{#if icone === 'sucesso'}
		<span
			aria-hidden="true"
			class="mb-4 grid size-12 place-items-center rounded-tile bg-accent-soft text-accent-soft-ink"
		>
			<Icone nome="check" tamanho={24} />
		</span>
	{:else if icone === 'marca'}
		<span
			aria-hidden="true"
			class="mb-4 grid size-12 place-items-center rounded-tile bg-lavender-soft text-primary-soft-ink"
		>
			<Icone nome="marca" tamanho={20} />
		</span>
	{/if}
	<h1
		class="font-display text-[28px] leading-tight font-bold tracking-[-0.02em] text-balance text-ink sm:text-[32px]"
	>
		{titulo}
	</h1>
	{#if children}
		<div class="mt-1.5 text-sm text-ink-2">{@render children()}</div>
	{/if}
</div>
