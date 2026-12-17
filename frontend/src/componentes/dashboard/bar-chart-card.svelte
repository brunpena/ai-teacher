<script lang="ts">
	import type { Snippet } from 'svelte';
	import Card from '#componentes/ui/card.svelte';
	import { formatarNumero } from '#lib/formatadores.ts';

	/**
	 * Gráfico de barras em SVG próprio (DESIGN.md, seção 7). Barras em `chart-base`; a barra em
	 * foco (a do hover ou, sem hover, a de maior valor) em `chart-1` com hachura. Tooltip em
	 * pílula `strong`. Para leitores de tela há um resumo e uma tabela oculta com todos os valores.
	 */
	export interface BarraDado {
		/** Texto do eixo (ex.: "14/12"). */
		rotulo: string;
		valor: number;
		/** Texto do tooltip e da tabela (ex.: "14/12/2026"). Padrão: `rotulo`. */
		detalhe?: string;
	}

	let {
		titulo,
		subtitulo = null,
		dados,
		unidade = 'perguntas',
		unidadeSingular = 'pergunta',
		vazio = 'Sem dados no período.',
		acoes,
		class: classe = ''
	}: {
		titulo: string;
		subtitulo?: string | null;
		dados: BarraDado[];
		/** Plural e singular da grandeza, usados no tooltip e no resumo. */
		unidade?: string;
		unidadeSingular?: string;
		vazio?: string;
		/** Controle à direita do título (ex.: seletor de período). */
		acoes?: Snippet;
		class?: string;
	} = $props();

	const uid = $props.id();
	const ALTURA = 220;
	const MARGEM = { topo: 16, base: 28, esquerda: 32, direita: 8 };

	let largura = $state(640);
	let larguraTip = $state(160);
	let hover = $state<number | null>(null);

	const maximo = $derived(Math.max(1, ...dados.map((d) => d.valor)));
	// Teto "redondo" do eixo para a grade ter 4 linhas inteiras.
	const teto = $derived(Math.max(4, Math.ceil(maximo / 4) * 4));
	const total = $derived(dados.reduce((soma, d) => soma + d.valor, 0));
	const indiceMax = $derived(
		dados.length ? dados.reduce((m, d, i) => (d.valor > dados[m].valor ? i : m), 0) : -1
	);
	const foco = $derived(hover ?? indiceMax);

	const areaL = $derived(Math.max(10, largura - MARGEM.esquerda - MARGEM.direita));
	const areaA = ALTURA - MARGEM.topo - MARGEM.base;
	const passo = $derived(dados.length ? areaL / dados.length : areaL);
	const larguraBarra = $derived(Math.min(36, Math.max(4, passo * 0.62)));
	const raio = $derived(Math.min(8, larguraBarra / 2));
	// Um rótulo a cada ~44px de eixo (no máximo 8), para não se sobreporem no celular.
	const maxRotulos = $derived(Math.max(2, Math.min(8, Math.floor(areaL / 44))));
	const cadaN = $derived(Math.max(1, Math.ceil(dados.length / maxRotulos)));

	const grade = $derived([0, 1, 2, 3, 4].map((i) => (teto / 4) * i));
	const y = (v: number) => MARGEM.topo + areaA - (v / teto) * areaA;
	const x = (i: number) => MARGEM.esquerda + passo * i + (passo - larguraBarra) / 2;

	/** Barra com topo arredondado e base reta, ancorada na linha de base. */
	function caminho(i: number, v: number): string {
		const altura = Math.max(v > 0 ? 2 : 0, areaA * (v / teto));
		if (altura === 0) return '';
		const r = Math.min(raio, altura);
		const x0 = x(i);
		const x1 = x0 + larguraBarra;
		const base = MARGEM.topo + areaA;
		const topo = base - altura;
		return `M${x0},${base}V${topo + r}Q${x0},${topo} ${x0 + r},${topo}H${x1 - r}Q${x1},${topo} ${x1},${topo + r}V${base}Z`;
	}

	const resumo = $derived(
		dados.length
			? `${titulo}: ${formatarNumero(total)} ${total === 1 ? unidadeSingular : unidade} em ${dados.length} dias. Maior valor: ${formatarNumero(dados[indiceMax].valor)} em ${dados[indiceMax].detalhe ?? dados[indiceMax].rotulo}.`
			: vazio
	);

	const tip = $derived(
		hover !== null
			? {
					// Presa dentro do card: no celular não cria rolagem horizontal na página
					esquerda: Math.min(
						Math.max(x(hover) + larguraBarra / 2, larguraTip / 2),
						Math.max(larguraTip / 2, largura - larguraTip / 2)
					),
					topo: Math.max(0, y(dados[hover].valor) - 40)
				}
			: null
	);
</script>

<Card class="flex flex-col gap-4 max-sm:p-4 {classe}">
	<div class="flex flex-wrap items-start justify-between gap-3">
		<div class="min-w-0">
			<h3 class="text-[15px] font-semibold text-ink">{titulo}</h3>
			{#if subtitulo}<p class="mt-0.5 text-xs text-ink-2">{subtitulo}</p>{/if}
		</div>
		{#if acoes}{@render acoes()}{/if}
	</div>

	{#if dados.length === 0}
		<p class="py-10 text-center text-sm text-ink-2">{vazio}</p>
	{:else}
		<div class="relative" bind:clientWidth={largura}>
			<svg
				width={largura}
				height={ALTURA}
				viewBox="0 0 {largura} {ALTURA}"
				role="img"
				aria-label={resumo}
				class="block w-full overflow-visible"
				onpointerleave={(e) => {
					// No toque a barra tocada continua em foco até tocar em outra
					if (e.pointerType === 'mouse') hover = null;
				}}
			>
				<defs>
					<pattern
						id="hachura-{uid}"
						width="7"
						height="7"
						patternUnits="userSpaceOnUse"
						patternTransform="rotate(45)"
					>
						<rect width="7" height="7" fill="var(--chart-1)" />
						<rect width="2" height="7" fill="white" fill-opacity="0.22" />
					</pattern>
				</defs>

				{#each grade as v (v)}
					<line
						x1={MARGEM.esquerda}
						x2={largura - MARGEM.direita}
						y1={y(v)}
						y2={y(v)}
						stroke="var(--chart-grid)"
						stroke-dasharray={v === 0 ? undefined : '4 4'}
					/>
					<text
						x={MARGEM.esquerda - 8}
						y={y(v) + 4}
						text-anchor="end"
						class="fill-ink-3 text-[11px] tabular-nums"
					>
						{formatarNumero(v)}
					</text>
				{/each}

				{#each dados as d, i (i)}
					<!-- Área de toque maior que a barra -->
					<rect
						x={MARGEM.esquerda + passo * i}
						y={MARGEM.topo}
						width={passo}
						height={areaA}
						fill="transparent"
						role="presentation"
						onpointerenter={() => (hover = i)}
						onpointermove={() => (hover = i)}
					/>
					<path
						d={caminho(i, d.valor)}
						fill={i === foco ? `url(#hachura-${uid})` : 'var(--chart-base)'}
						class="barra pointer-events-none"
						style="animation-delay: {Math.min(i * 15, 300)}ms"
					/>
					{#if i % cadaN === 0}
						<text
							x={x(i) + larguraBarra / 2}
							y={ALTURA - 8}
							text-anchor="middle"
							class="fill-ink-3 text-[11px] tabular-nums"
						>
							{d.rotulo}
						</text>
					{/if}
				{/each}
			</svg>

			{#if tip && hover !== null}
				<div
					role="presentation"
					bind:clientWidth={larguraTip}
					class="pointer-events-none absolute -translate-x-1/2 rounded-full bg-strong px-3 py-1.5 text-xs font-medium whitespace-nowrap text-strong-ink tabular-nums"
					style="left: {tip.esquerda}px; top: {tip.topo}px"
				>
					{dados[hover].detalhe ?? dados[hover].rotulo}:
					{formatarNumero(dados[hover].valor)}
					{dados[hover].valor === 1 ? unidadeSingular : unidade}
				</div>
			{/if}
		</div>

		<table class="sr-only">
			<caption>{titulo}</caption>
			<thead><tr><th scope="col">Dia</th><th scope="col">{unidade}</th></tr></thead>
			<tbody>
				{#each dados as d, i (i)}
					<tr><th scope="row">{d.detalhe ?? d.rotulo}</th><td>{d.valor}</td></tr>
				{/each}
			</tbody>
		</table>
	{/if}
</Card>

<style>
	.barra {
		transform-box: fill-box;
		transform-origin: bottom;
		animation: crescer 600ms ease-out both;
	}
	@keyframes crescer {
		from {
			transform: scaleY(0);
		}
		to {
			transform: scaleY(1);
		}
	}
	@media (prefers-reduced-motion: reduce) {
		.barra {
			animation: none;
		}
	}
</style>
