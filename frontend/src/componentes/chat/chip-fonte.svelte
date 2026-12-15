<script lang="ts">
	import Icone from '#componentes/ui/icone.svelte';
	import type { Fonte } from '#tipos/index.ts';

	/**
	 * Chip de fonte de uma resposta (RF-31, DESIGN.md seção 7): material e página.
	 * Com `onabrir` vira botão (ex.: o professor abre o PDF na área de teste); sem ele é só
	 * informativo. Material removido aparece marcado (RN-12) e nunca é clicável.
	 */
	let { fonte, onabrir }: { fonte: Fonte; onabrir?: (fonte: Fonte) => void } = $props();

	const texto = $derived(
		fonte.pagina !== null ? `${fonte.titulo}, p. ${fonte.pagina}` : fonte.titulo
	);
	const clicavel = $derived(!!onabrir && !fonte.removido);
	const classes = $derived([
		'inline-flex max-w-full items-center gap-2 rounded-tile border border-line bg-card px-3 py-2 text-left text-xs max-md:min-h-11',
		clicavel &&
			'transition-colors duration-150 ease-out hover:bg-muted focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none'
	]);
</script>

{#snippet conteudo()}
	<span
		class="grid size-6 shrink-0 place-items-center rounded-md bg-primary-soft text-primary-soft-ink"
	>
		<Icone nome="documento" tamanho={14} />
	</span>
	<span class="min-w-0">
		<span class="text-ink-2">Fonte:</span>
		<span class={['font-medium text-ink', fonte.removido && 'line-through']}>{texto}</span>
		{#if fonte.removido}
			<span class="text-ink-2">(material removido)</span>
		{/if}
	</span>
{/snippet}

{#if clicavel}
	<button type="button" class={classes} title="Abrir {texto}" onclick={() => onabrir?.(fonte)}>
		{@render conteudo()}
	</button>
{:else}
	<span class={classes}>{@render conteudo()}</span>
{/if}
