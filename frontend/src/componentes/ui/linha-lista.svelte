<script lang="ts">
	import type { Snippet } from 'svelte';
	import { cn } from '#lib/classes.ts';
	import Icone from './icone.svelte';
	import type { NomeIcone } from './icones.ts';

	/**
	 * Linha de 56px de uma lista com divisor (`ListCard` e afins). Com `href`, a linha inteira é
	 * um link.
	 * - `fim`: conteúdo à direita (badge, data, número, ações).
	 * - `abaixo`: conteúdo extra embaixo do título e da descrição (ex.: o que no celular desce
	 *   da direita para não espremer o nome). Com ele, o ícone se alinha ao topo no mobile.
	 * Abaixo de 360px o ícone some, para o título caber.
	 */
	let {
		titulo,
		descricao = null,
		icone = null,
		href = null,
		class: classe = '',
		fim,
		abaixo
	}: {
		titulo: string;
		descricao?: string | null;
		icone?: NomeIcone | null;
		href?: string | null;
		class?: string;
		fim?: Snippet;
		abaixo?: Snippet;
	} = $props();

	const base =
		'flex min-h-14 items-center gap-3 py-2 focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none';
</script>

{#snippet conteudo()}
	{#if icone}
		<span
			class={[
				'grid size-9 shrink-0 place-items-center rounded-tile bg-muted text-ink-2 max-[359px]:hidden',
				abaixo && 'self-start max-md:mt-0.5 md:self-center'
			]}
		>
			<Icone nome={icone} tamanho={18} />
		</span>
	{/if}
	<div class="min-w-0 flex-1">
		<p class="truncate text-sm font-medium text-ink" title={titulo}>{titulo}</p>
		{#if descricao}
			<p class="truncate text-xs text-ink-2 tabular-nums">{descricao}</p>
		{/if}
		{#if abaixo}{@render abaixo()}{/if}
	</div>
	{#if fim}
		<div class="flex shrink-0 items-center gap-2 text-xs text-ink-2 tabular-nums">
			{@render fim()}
		</div>
	{/if}
{/snippet}

{#if href}
	<li>
		<a
			{href}
			class={cn(
				base,
				'-mx-2 rounded-tile px-2 transition-colors duration-150 ease-out hover:bg-muted active:bg-muted',
				classe
			)}
		>
			{@render conteudo()}
		</a>
	</li>
{:else}
	<li class={cn(base, classe)}>
		{@render conteudo()}
	</li>
{/if}
