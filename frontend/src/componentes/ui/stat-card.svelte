<script lang="ts">
	import Badge from './badge.svelte';
	import Card from './card.svelte';
	import Icone from './icone.svelte';
	import TileIcone from './tile-icone.svelte';
	import type { NomeIcone } from './icones.ts';

	/**
	 * KPI (DESIGN.md, seção 7): ícone em tile tintado + título, número grande em Jost Bold
	 * e, opcionalmente, badge de variação e meta. Queda usa o badge neutro, não vermelho.
	 */
	let {
		titulo,
		valor,
		icone,
		tom = 'primary',
		variacao = null,
		meta = null,
		class: classe = ''
	}: {
		titulo: string;
		valor: string | number;
		icone: NomeIcone;
		tom?: 'primary' | 'lavender' | 'accent';
		/** Texto da variação, ex.: "6,8%". Com `positiva`, o badge vira lime suave. */
		variacao?: { texto: string; positiva: boolean } | null;
		meta?: string | null;
		class?: string;
	} = $props();
</script>

<Card class="flex flex-col gap-4 {classe}">
	<div class="flex items-center gap-3">
		<TileIcone {icone} {tom} />
		<h3 class="min-w-0 text-[15px] font-semibold text-ink">{titulo}</h3>
	</div>
	<div class="flex flex-wrap items-end gap-x-3 gap-y-1">
		<p
			class="font-display text-[30px] leading-none font-bold tracking-[-0.02em] text-ink tabular-nums"
		>
			{valor}
		</p>
		{#if variacao}
			<Badge variante={variacao.positiva ? 'accent' : 'neutra'}>
				<Icone nome="seta-cima-direita" tamanho={12} class={variacao.positiva ? '' : 'rotate-90'} />
				<span class="sr-only">{variacao.positiva ? 'Alta de' : 'Queda de'}</span>
				{variacao.texto}
			</Badge>
		{/if}
		{#if meta}
			<p class="text-xs text-ink-3">{meta}</p>
		{/if}
	</div>
</Card>
