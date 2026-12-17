<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import type { Snippet } from 'svelte';
	import Icone from './icone.svelte';

	/**
	 * Linha de erro curta (campo de formulário, item de lista): texto `ink` com o ícone em
	 * `danger`, porque o vermelho sozinho não passa AA em texto pequeno.
	 */
	let {
		id = undefined,
		class: classe = '',
		children
	}: { id?: string; class?: string; children: Snippet } = $props();
</script>

<p {id} class={cn('flex items-start gap-1.5 text-xs text-ink', classe)}>
	<Icone nome="alerta" tamanho={14} class="mt-px shrink-0 text-danger" />
	<span>{@render children()}</span>
</p>
