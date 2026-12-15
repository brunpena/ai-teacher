<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import type { Snippet } from 'svelte';
	import type { HTMLAnchorAttributes, HTMLButtonAttributes } from 'svelte/elements';
	import Icone from './icone.svelte';

	/**
	 * Botões da identidade (DESIGN.md, seção 7):
	 * - primario: lime com texto Deep Plum (CTA principal da tela)
	 * - secundario: contorno na cor do texto
	 * - ghost: texto ink-2, fundo muted no hover
	 * - perigo: fundo danger com texto Deep Plum (só a confirmação final de apagar/desativar)
	 * Com `href`, vira um link com a mesma aparência.
	 * `carregando` desabilita o botão e mostra um anel girando antes do texto.
	 */
	type Variante = 'primario' | 'secundario' | 'ghost' | 'perigo';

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
		ghost: 'text-ink-2 hover:bg-muted hover:text-ink',
		perigo: 'bg-danger text-danger-ink hover:bg-danger/85'
	};

	const classes = $derived(
		cn(
			'inline-flex h-12 shrink-0 items-center justify-center gap-2 rounded-full px-6 text-sm font-semibold whitespace-nowrap select-none',
			'transition-colors duration-150 ease-out',
			'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none',
			'disabled:cursor-not-allowed disabled:opacity-60',
			estilos[variante],
			larguraTotal && 'w-full',
			classe
		)
	);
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
		{#if carregando}
			<span
				aria-hidden="true"
				class="size-4 shrink-0 animate-spin rounded-full border-2 border-current border-r-transparent motion-reduce:animate-none"
			></span>
		{/if}
		{@render children()}
		{#if seta && !carregando}
			<Icone nome="seta-direita" tamanho={18} />
		{/if}
	</button>
{/if}
