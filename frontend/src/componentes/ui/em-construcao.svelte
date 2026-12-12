<script lang="ts">
	import type { Snippet } from 'svelte';
	import EstadoVazio from './estado-vazio.svelte';

	// Tela provisória de uma rota que ainda não foi construída (estado vazio do DESIGN.md, seção 7).
	// `acoes` aparece à direita do cabeçalho (ex.: botão de sair).
	let { titulo, descricao, acoes }: { titulo: string; descricao: string; acoes?: Snippet } =
		$props();
</script>

<svelte:head>
	<title>{titulo} · aivo</title>
</svelte:head>

<main class="min-h-dvh bg-canvas p-3 sm:p-4">
	<div
		class="flex min-h-[calc(100dvh-1.5rem)] flex-col rounded-shell border border-line bg-surface p-6 sm:min-h-[calc(100dvh-2rem)] sm:p-8"
	>
		<header class="flex flex-wrap items-start justify-between gap-4">
			<div>
				<h1
					class="font-display text-[30px] leading-tight font-bold tracking-[-0.02em] sm:text-[32px]"
				>
					{titulo}
				</h1>
				<p class="mt-1 text-sm text-ink-2">{descricao}</p>
			</div>
			{#if acoes}
				<div class="flex items-center gap-2">{@render acoes()}</div>
			{/if}
		</header>

		<EstadoVazio
			class="mt-6 flex-1"
			titulo="Em construção"
			descricao="Esta área ainda está sendo preparada."
		/>
	</div>
</main>
