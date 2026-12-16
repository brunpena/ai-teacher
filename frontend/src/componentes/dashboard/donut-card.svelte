<script lang="ts">
	import { onMount } from 'svelte';
	import Card from '#componentes/ui/card.svelte';
	import { formatarNumero, formatarPercentual } from '#lib/formatadores.ts';

	/**
	 * Donut aberto (arco de 270°) em SVG próprio (DESIGN.md, seção 7). Até 4 segmentos em
	 * `chart-1`..`chart-4`, na ordem; o excedente é somado em "Outros" (`chart-base`).
	 * O valor central e a legenda ficam em `ink`; a cor só marca a identidade.
	 */
	export interface FatiaDado {
		rotulo: string;
		valor: number;
	}

	let {
		titulo,
		subtitulo = null,
		dados,
		rotuloTotal = 'perguntas',
		vazio = 'Sem dados no período.',
		class: classe = ''
	}: {
		titulo: string;
		subtitulo?: string | null;
		dados: FatiaDado[];
		/** Legenda sob o número central. */
		rotuloTotal?: string;
		vazio?: string;
		class?: string;
	} = $props();

	const CORES = ['var(--chart-1)', 'var(--chart-2)', 'var(--chart-3)', 'var(--chart-4)'];
	const R = 64;
	const C = 2 * Math.PI * R;
	const ARCO = 0.75 * C;
	const ESPACO = 3;

	let montado = $state(false);
	let hover = $state<number | null>(null);
	onMount(() => (montado = true));

	const total = $derived(dados.reduce((s, d) => s + d.valor, 0));
	const fatias = $derived.by(() => {
		const ordenado = [...dados].filter((d) => d.valor > 0).sort((a, b) => b.valor - a.valor);
		const topo = ordenado.slice(0, 4);
		const resto = ordenado.slice(4).reduce((s, d) => s + d.valor, 0);
		const lista = topo.map((d, i) => ({ ...d, cor: CORES[i] }));
		if (resto > 0) lista.push({ rotulo: 'Outros', valor: resto, cor: 'var(--chart-base)' });
		let inicio = 0;
		return lista.map((f) => {
			const fracao = total ? f.valor / total : 0;
			const comprimento = Math.max(0, fracao * ARCO - (lista.length > 1 ? ESPACO : 0));
			const item = { ...f, fracao, comprimento, inicio };
			inicio += fracao * ARCO;
			return item;
		});
	});

	// Mouse: o hover destaca a fatia. Toque: tocar alterna o destaque (não há "sair" no toque).
	function entrar(e: PointerEvent, i: number) {
		if (e.pointerType === 'mouse') hover = i;
	}
	function sair(e: PointerEvent) {
		if (e.pointerType === 'mouse') hover = null;
	}
	function tocar(e: PointerEvent, i: number) {
		if (e.pointerType !== 'mouse') hover = hover === i ? null : i;
	}

	const ativa = $derived(hover !== null ? fatias[hover] : null);
	const resumo = $derived(
		fatias.length
			? `${titulo}: ${fatias.map((f) => `${f.rotulo} ${formatarNumero(f.valor)} (${formatarPercentual(f.fracao)})`).join('; ')}.`
			: vazio
	);
</script>

<Card class="flex flex-col gap-4 max-sm:p-4 {classe}">
	<div>
		<h3 class="text-[15px] font-semibold text-ink">{titulo}</h3>
		{#if subtitulo}<p class="mt-0.5 text-xs text-ink-2">{subtitulo}</p>{/if}
	</div>

	{#if fatias.length === 0}
		<p class="py-10 text-center text-sm text-ink-2">{vazio}</p>
	{:else}
		<div class="flex flex-col items-center gap-5">
			<div class="relative size-44 shrink-0">
				<svg viewBox="0 0 160 160" role="img" aria-label={resumo} class="size-full">
					<g transform="rotate(135 80 80)">
						<circle
							cx="80"
							cy="80"
							r={R}
							fill="none"
							stroke="var(--chart-grid)"
							stroke-width="18"
							stroke-dasharray="{ARCO} {C}"
						/>
						{#each fatias as f, i (f.rotulo)}
							<circle
								cx="80"
								cy="80"
								r={R}
								fill="none"
								stroke={f.cor}
								stroke-width={hover === i ? 22 : 18}
								stroke-dasharray="{montado ? f.comprimento : 0} {C}"
								stroke-dashoffset={-f.inicio - (fatias.length > 1 ? ESPACO / 2 : 0)}
								class="fatia"
								role="presentation"
								onpointerenter={(e) => entrar(e, i)}
								onpointerleave={sair}
								onpointerup={(e) => tocar(e, i)}
							/>
						{/each}
					</g>
				</svg>
				<div class="pointer-events-none absolute inset-0 grid place-items-center text-center">
					<div class="max-w-[96px]">
						<p
							class="font-display text-[28px] leading-none font-bold tracking-[-0.02em] text-ink tabular-nums"
						>
							{formatarNumero(ativa ? ativa.valor : total)}
						</p>
						<p class="mt-1 truncate text-xs text-ink-2">{ativa ? ativa.rotulo : rotuloTotal}</p>
					</div>
				</div>
			</div>

			<ul class="flex w-full flex-col gap-2">
				{#each fatias as f, i (f.rotulo)}
					<li
						class="flex min-h-8 items-center gap-2.5 text-sm"
						onpointerenter={(e) => entrar(e, i)}
						onpointerleave={sair}
						onpointerup={(e) => tocar(e, i)}
					>
						<span
							aria-hidden="true"
							class="size-2 shrink-0 rounded-full"
							style="background-color: {f.cor}"
						></span>
						<span class="min-w-0 flex-1 truncate text-ink" title={f.rotulo}>{f.rotulo}</span>
						<span class="text-xs text-ink-2 tabular-nums">
							{formatarNumero(f.valor)} · {formatarPercentual(f.fracao)}
						</span>
					</li>
				{/each}
			</ul>
		</div>
	{/if}
</Card>

<style>
	.fatia {
		transition:
			stroke-dasharray 600ms ease-out,
			stroke-width 150ms ease-out;
	}
	@media (prefers-reduced-motion: reduce) {
		.fatia {
			transition: none;
		}
	}
</style>
