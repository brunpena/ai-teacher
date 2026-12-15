<script lang="ts">
	// Style guide interno (docs/design/DESIGN.md, seção 9). Todo componente novo entra aqui.
	import PainelTokens from '#componentes/design/painel-tokens.svelte';
	import VitrineComponentes from '#componentes/design/vitrine-componentes.svelte';
	import GavetaNavegacao from '#componentes/layout/gaveta-navegacao.svelte';
	import { ITENS_POR_PAPEL } from '#lib/navegacao.ts';
	import { storeTema } from '#store/store-tema.svelte.ts';
</script>

<svelte:head>
	<title>Design · aivo</title>
</svelte:head>

<main class="min-h-dvh bg-canvas p-3 sm:p-4">
	<div class="rounded-shell border border-line bg-surface p-6 sm:p-8">
		<header class="flex flex-wrap items-center justify-between gap-4">
			<div>
				<h1 class="font-display text-[32px] font-bold tracking-[-0.02em]">Design system</h1>
				<p class="text-sm text-ink-2">Tokens, tipografia e componentes do aivo nos dois temas.</p>
			</div>
			<button
				type="button"
				onclick={() => storeTema.alternar()}
				class="rounded-full border border-ink px-5 py-2.5 text-sm font-medium text-ink transition-colors duration-150 ease-out hover:bg-muted focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none"
			>
				Tema da página: {storeTema.atual}
			</button>
		</header>

		<div class="mt-8 grid gap-5 lg:grid-cols-2">
			<PainelTokens titulo="Tema claro" />
			<PainelTokens titulo="Tema escuro" escuro />
		</div>

		<div class="mt-5 grid gap-5 lg:grid-cols-2">
			<VitrineComponentes titulo="Componentes · claro" />
			<VitrineComponentes titulo="Componentes · escuro" escuro />
		</div>
	</div>
</main>

<!-- Gaveta de exemplo, aberta pela bolinha da vitrine (layout mobile) -->
<GavetaNavegacao itens={ITENS_POR_PAPEL.admin} id="gaveta-demo" />
