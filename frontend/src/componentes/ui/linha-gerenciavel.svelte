<script lang="ts">
	import type { Snippet } from 'svelte';

	/**
	 * Linha de lista com ação (membros, convites, disciplinas do admin). Do `sm` para cima:
	 * dados à esquerda, selos e ação à direita. No mobile, os selos e a ação descem para
	 * uma linha própria, com a ação no canto e alvo de toque de 44px.
	 */
	let { principal, selos, acao }: { principal: Snippet; selos?: Snippet; acao?: Snippet } =
		$props();
</script>

<li class="flex flex-col gap-3 py-4 sm:flex-row sm:items-center sm:justify-between sm:gap-4">
	<div class="min-w-0 sm:flex-1">{@render principal()}</div>
	<div class="flex items-center justify-between gap-2 sm:shrink-0 sm:justify-end">
		<div class="flex flex-wrap items-center gap-2">{@render selos?.()}</div>
		{@render acao?.()}
	</div>
</li>
