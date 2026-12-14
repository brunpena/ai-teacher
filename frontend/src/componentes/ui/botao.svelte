<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { HTMLAnchorAttributes, HTMLButtonAttributes } from 'svelte/elements';
	import Icone from './icone.svelte';

	/**
	 * Botões da identidade (DESIGN.md, seção 7):
	 * - primario: lime com texto Deep Plum (CTA principal da tela)
	 * - secundario: contorno na cor do texto
	 * - ghost: texto ink-2, fundo muted no hover
	 * Com `href`, vira um link com a mesma aparência.
	 */
	type Variante = 'primario' | 'secundario' | 'ghost';

	let {
		variante = 'primario',
		seta = false,
		carregando = false,
		larguraTotal = false,
		type = 'button',
		disabled = false,
		href = undefined,
		class: classe = '',
		children,
		...resto
	}: HTMLButtonAttributes & {
		href?: HTMLAnchorAttributes['href'];
		variante?: Variante;
		seta?: boolean;
		carregando?: boolean;
		larguraTotal?: boolean;
		children: Snippet;
	} = $props();

	const estilos: Record<Variante, string> = {
		primario: 'bg-accent text-accent-ink hover:bg-accent-hover',
		secundario: 'border border-ink text-ink hover:bg-muted',
		ghost: 'text-ink-2 hover:bg-muted hover:text-ink'
	};

	const classes = $derived([
		'inline-flex h-12 items-center justify-center gap-2 rounded-full px-6 text-sm font-semibold',
		'transition-colors duration-150 ease-out',
		'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none',
		'disabled:cursor-not-allowed disabled:opacity-60',
		estilos[variante],
		larguraTotal && 'w-full',
		classe
	]);
</script>

{#if href}
	<a {href} class={classes}>
		{@render children()}
		{#if seta}
			<Icone nome="seta-direita" tamanho={18} />
		{/if}
	</a>
{:else}
	<button
		{type}
		disabled={disabled || carregando}
		aria-busy={carregando || undefined}
		class={classes}
		{...resto}
	>
		{@render children()}
		{#if seta && !carregando}
			<Icone nome="seta-direita" tamanho={18} />
		{/if}
	</button>
{/if}
