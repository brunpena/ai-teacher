<script lang="ts">
	/**
	 * Indicador de que o tutor está escrevendo (DESIGN.md, seção 7): três pontos `primary` numa
	 * pílula `primary-soft` e o ✦ pulsando. Sem animação com `prefers-reduced-motion`.
	 */
	let { rotulo = 'O tutor está escrevendo…' }: { rotulo?: string } = $props();
</script>

<div role="status" class="inline-flex items-center gap-2">
	<span aria-hidden="true" class="animate-pulse text-base text-primary motion-reduce:animate-none">
		✦
	</span>
	<span
		aria-hidden="true"
		class="inline-flex items-center gap-1 rounded-full bg-primary-soft px-3 py-2"
	>
		{#each [0, 150, 300] as atraso (atraso)}
			<span
				class="size-1.5 animate-bounce rounded-full bg-primary motion-reduce:animate-none"
				style:animation-delay="{atraso}ms"
			></span>
		{/each}
	</span>
	<span class="sr-only">{rotulo}</span>
</div>
