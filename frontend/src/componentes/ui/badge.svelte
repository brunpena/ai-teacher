<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import type { Snippet } from 'svelte';

	/**
	 * Pílula de status. `danger` mantém o fundo neutro e só o ponto em `danger`
	 * (o vermelho sozinho não passa AA em texto pequeno).
	 */
	type Variante = 'neutra' | 'primary' | 'accent' | 'danger';

	let {
		variante = 'neutra',
		class: classe = '',
		children
	}: { variante?: Variante; class?: string; children: Snippet } = $props();

	const estilos: Record<Variante, string> = {
		neutra: 'bg-muted text-ink-2',
		primary: 'bg-primary-soft text-primary-soft-ink',
		accent: 'bg-accent-soft text-accent-soft-ink',
		danger: 'bg-muted text-ink'
	};
</script>

<span
	class={cn(
		'inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium whitespace-nowrap',
		estilos[variante],
		classe
	)}
>
	{#if variante === 'danger'}
		<span aria-hidden="true" class="size-2 rounded-full bg-danger"></span>
	{/if}
	{@render children()}
</span>
