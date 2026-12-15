<script lang="ts">
	import type { Snippet } from 'svelte';
	import Icone from './icone.svelte';
	import type { NomeIcone } from './icones.ts';

	/**
	 * Linha de 56px de um `ListCard`. Com `href`, a linha inteira é um link.
	 * `fim` é o conteúdo à direita (badge, data, número).
	 */
	let {
		titulo,
		descricao = null,
		icone = null,
		href = null,
		fim
	}: {
		titulo: string;
		descricao?: string | null;
		icone?: NomeIcone | null;
		href?: string | null;
		fim?: Snippet;
	} = $props();

	const base =
		'flex min-h-14 items-center gap-3 py-2 focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none';
</script>

{#snippet conteudo()}
	{#if icone}
		<span class="grid size-9 shrink-0 place-items-center rounded-tile bg-muted text-ink-2">
			<Icone nome={icone} tamanho={18} />
		</span>
	{/if}
	<span class="min-w-0 flex-1">
		<span class="block truncate text-sm font-medium text-ink">{titulo}</span>
		{#if descricao}
			<span class="block truncate text-xs text-ink-2">{descricao}</span>
		{/if}
	</span>
	{#if fim}
		<span class="flex shrink-0 items-center gap-2 text-xs text-ink-2 tabular-nums">
			{@render fim()}
		</span>
	{/if}
{/snippet}

<li>
	{#if href}
		<a
			{href}
			class={[
				base,
				'-mx-2 rounded-tile px-2 transition-colors duration-150 ease-out hover:bg-muted active:bg-muted'
			]}
		>
			{@render conteudo()}
		</a>
	{:else}
		<div class={base}>
			{@render conteudo()}
		</div>
	{/if}
</li>
