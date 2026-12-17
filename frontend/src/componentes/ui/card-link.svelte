<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import type { Snippet } from 'svelte';

	/**
	 * Card inteiro clicável (atalhos, disciplinas): o link é o card, com a sombra maior no
	 * hover (DESIGN.md, seção 6) e o anel de foco do lado de fora.
	 */
	let {
		href,
		class: classe = '',
		children
	}: { href: string; class?: string; children: Snippet } = $props();
</script>

<a
	{href}
	class={cn(
		'group block h-full rounded-card border border-line bg-card p-4 shadow-card transition-shadow duration-200 ease-out hover:shadow-card-hover motion-reduce:transition-none sm:p-6',
		'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-canvas focus-visible:outline-none md:focus-visible:ring-offset-surface',
		classe
	)}
>
	{@render children()}
</a>
