<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import type { Snippet } from 'svelte';
	import Icone from './icone.svelte';

	/**
	 * Aviso dentro de um formulário ou card (ex.: erro de login).
	 * Fundo `muted`, texto `ink` e só o ícone em `danger`, para manter contraste AA nos dois temas.
	 */
	let {
		tipo = 'erro',
		class: classe = '',
		children
	}: { tipo?: 'erro' | 'info'; class?: string; children: Snippet } = $props();
</script>

<div
	role={tipo === 'erro' ? 'alert' : 'status'}
	class={cn('flex items-start gap-3 rounded-tile border border-line bg-muted p-3.5', classe)}
>
	<Icone
		nome="alerta"
		tamanho={18}
		class={tipo === 'erro' ? 'mt-px text-danger' : 'mt-px text-primary'}
	/>
	<p class="text-sm text-ink">{@render children()}</p>
</div>
