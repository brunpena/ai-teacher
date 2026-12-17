<script lang="ts" module>
	// O renderizador (markdown-it + KaTeX + highlight.js) é o maior pedaço do chat: baixa uma
	// vez, sob demanda, e fica em cache para todas as respostas (COMPONENTES.md, seção 2).
	type Renderizar = (texto: string) => string;
	let renderizador = $state<Renderizar | null>(null);
	let carregando: Promise<void> | null = null;

	export function carregarRenderizador() {
		carregando ??= import('#lib/markdown.ts').then((m) => {
			renderizador = m.renderizarMarkdown;
		});
		return carregando;
	}
</script>

<script lang="ts">
	/**
	 * Texto em markdown da resposta do tutor (RF-32): listas, código com destaque e fórmulas.
	 * O HTML vem de `renderizarMarkdown`, que não aceita HTML cru e sanitiza a saída (XSS).
	 * Enquanto o renderizador chega, mostra o texto puro no mesmo lugar.
	 */
	let { texto }: { texto: string } = $props();

	$effect(() => {
		void carregarRenderizador();
	});

	const html = $derived(renderizador ? renderizador(texto) : null);
</script>

<div class="md text-sm leading-relaxed text-ink max-md:text-[15px]">
	{#if html !== null}
		<!-- eslint-disable-next-line svelte/no-at-html-tags -- HTML sanitizado em lib/markdown.ts -->
		{@html html}
	{:else}
		<p class="whitespace-pre-wrap">{texto}</p>
	{/if}
</div>

<style>
	.md :global(> * + *) {
		margin-top: 0.75em;
	}
	.md :global(h1),
	.md :global(h2),
	.md :global(h3),
	.md :global(h4) {
		font-family: var(--font-display);
		font-weight: 700;
		letter-spacing: -0.01em;
		margin-top: 1em;
	}
	.md :global(h1) {
		font-size: 1.25rem;
	}
	.md :global(h2) {
		font-size: 1.125rem;
	}
	.md :global(h3),
	.md :global(h4) {
		font-size: 1rem;
	}
	.md :global(ul) {
		list-style: disc;
		padding-left: 1.25rem;
	}
	.md :global(ol) {
		list-style: decimal;
		padding-left: 1.25rem;
	}
	.md :global(li + li) {
		margin-top: 0.25em;
	}
	.md :global(strong) {
		font-weight: 600;
	}
	.md :global(a) {
		color: var(--primary-soft-ink);
		text-decoration: underline;
		text-underline-offset: 2px;
	}
	.md :global(a:focus-visible) {
		outline: 2px solid var(--primary);
		outline-offset: 2px;
		border-radius: 4px;
	}
	.md :global(blockquote) {
		border-left: 3px solid var(--line);
		padding-left: 0.75rem;
		color: var(--ink-2);
	}
	.md :global(table) {
		display: block;
		overflow-x: auto;
		border-collapse: collapse;
	}
	.md :global(th),
	.md :global(td) {
		border: 1px solid var(--line);
		padding: 0.375rem 0.625rem;
		text-align: left;
	}
	.md :global(hr) {
		border-color: var(--line);
	}
	/* Código inline e em bloco: fundo `card` sobre a resposta `lavender-soft` */
	.md :global(:not(pre) > code) {
		font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
		font-size: 0.85em;
		background: var(--card);
		border: 1px solid var(--line);
		border-radius: 6px;
		padding: 0.1em 0.35em;
	}
	.md :global(pre.md-codigo) {
		position: relative;
		overflow-x: auto;
		background: var(--card);
		border: 1px solid var(--line);
		border-radius: 12px;
		padding: 0.875rem 1rem;
		font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
		font-size: 0.8125rem;
		line-height: 1.6;
	}
	.md :global(.md-codigo-rotulo) {
		display: block;
		margin-bottom: 0.375rem;
		font-family: var(--font-sans);
		font-size: 0.6875rem;
		color: var(--ink-2);
		text-transform: uppercase;
		letter-spacing: 0.04em;
	}
	/* Destaque de sintaxe só com tokens (AA nos dois temas sobre `card`) */
	.md :global(.hljs-keyword),
	.md :global(.hljs-built_in),
	.md :global(.hljs-type),
	.md :global(.hljs-selector-tag),
	.md :global(.hljs-meta) {
		color: var(--primary-soft-ink);
		font-weight: 600;
	}
	.md :global(.hljs-string),
	.md :global(.hljs-regexp),
	.md :global(.hljs-attr),
	.md :global(.hljs-symbol) {
		color: var(--accent-soft-ink);
	}
	.md :global(.hljs-comment),
	.md :global(.hljs-quote) {
		color: var(--ink-2);
		font-style: italic;
	}
	.md :global(.hljs-number),
	.md :global(.hljs-literal),
	.md :global(.hljs-title),
	.md :global(.hljs-title.function_),
	.md :global(.hljs-params) {
		color: var(--ink);
		font-weight: 500;
	}
	/* Fórmulas em bloco rolam na horizontal em vez de estourar a bolha */
	.md :global(.katex-display) {
		overflow-x: auto;
		overflow-y: hidden;
		padding: 0.25rem 0;
	}
</style>
