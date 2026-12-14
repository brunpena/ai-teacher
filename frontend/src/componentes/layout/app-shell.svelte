<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { ItemNavegacao } from '#lib/navegacao.ts';
	import { ConteinerToasts } from '#componentes/ui/index.ts';
	import IconRail from './icon-rail.svelte';

	/**
	 * Casca do app logado (DESIGN.md, seção 7): `canvas` ao fundo e uma moldura `surface`
	 * de 32px com o IconRail e o conteúdo. No mobile o rail vira bottom bar e o conteúdo
	 * ganha folga embaixo. Também monta o container de toasts.
	 */
	let { itens, children }: { itens: ItemNavegacao[]; children: Snippet } = $props();
</script>

<div class="min-h-dvh bg-canvas p-3 sm:p-4">
	<div
		class="flex min-h-[calc(100dvh-1.5rem)] gap-4 rounded-shell border border-line bg-surface p-3 sm:min-h-[calc(100dvh-2rem)] sm:p-4"
	>
		<IconRail {itens} />
		<main class="flex min-w-0 flex-1 flex-col gap-6 p-2 pb-24 sm:p-4 md:pb-4">
			{@render children()}
		</main>
	</div>
</div>

<ConteinerToasts />
