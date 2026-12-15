<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import type { Snippet } from 'svelte';

	/**
	 * Card base (DESIGN.md, seções 5 e 7): raio 22px, borda `line`, sombra só no tema claro.
	 * `interativo` aumenta a sombra no hover (sem escala acima de 1.01).
	 */
	let {
		interativo = false,
		semPadding = false,
		class: classe = '',
		children
	}: { interativo?: boolean; semPadding?: boolean; class?: string; children: Snippet } = $props();
</script>

<section
	class={cn(
		'rounded-card border border-line bg-card shadow-card',
		!semPadding && 'p-4 sm:p-6',
		interativo &&
			'transition-shadow duration-200 ease-out hover:shadow-card-hover motion-reduce:transition-none',
		classe
	)}
>
	{@render children()}
</section>
