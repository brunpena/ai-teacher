<script lang="ts" generics="T">
	import type { Snippet } from 'svelte';
	import { cn } from '#lib/classes.ts';
	import { formatarContagem } from '#lib/formatadores.ts';
	import Card from './card.svelte';
	import EstadoVazio from './estado-vazio.svelte';

	/**
	 * Lista de gestão com filtros (membros, convites, disciplinas do admin): os filtros em
	 * cima, o estado vazio com ✦ quando nada sobra e, com itens, um card com o total (anunciado
	 * ao leitor de tela quando o filtro muda) e as linhas separadas por divisor `line`.
	 * No mobile cada linha empilha (dados em cima, ações embaixo); do `sm` para cima fica lado
	 * a lado. Quem chama já passa os `itens` filtrados e desenha o conteúdo de cada `linha`.
	 */
	let {
		itens,
		chave,
		singular,
		plural,
		vazioTitulo,
		vazioDescricao,
		classeLinha = '',
		filtros,
		linha
	}: {
		itens: T[];
		chave: (item: T) => string;
		/** Palavra do contador: "membro" / "membros". */
		singular: string;
		plural: string;
		vazioTitulo: string;
		vazioDescricao: string;
		/** Ajuste do `<li>` (ex.: espaçamento menor quando a linha já tem alvo de toque alto). */
		classeLinha?: string;
		filtros?: Snippet;
		linha: Snippet<[T]>;
	} = $props();
</script>

<div class="flex flex-col gap-3 md:gap-4">
	{#if filtros}{@render filtros()}{/if}

	{#if itens.length === 0}
		<EstadoVazio titulo={vazioTitulo} descricao={vazioDescricao} />
	{:else}
		<Card semPadding>
			<p class="px-4 pt-4 text-xs text-ink-2 tabular-nums sm:px-6" aria-live="polite">
				{formatarContagem(itens.length, singular, plural)}
			</p>
			<ul class="divide-y divide-line px-4 pb-2 sm:px-6">
				{#each itens as item (chave(item))}
					<li
						class={cn(
							'flex flex-col gap-3 py-4 sm:flex-row sm:items-center sm:justify-between sm:gap-4',
							classeLinha
						)}
					>
						{@render linha(item)}
					</li>
				{/each}
			</ul>
		</Card>
	{/if}
</div>
