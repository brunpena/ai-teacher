<script lang="ts">
	/**
	 * Estado de carregamento: `spinner` (arco em `primary`) ou `skeleton` (linhas em `muted`).
	 * Sem animação com `prefers-reduced-motion`.
	 */
	let {
		tipo = 'spinner',
		linhas = 3,
		rotulo = 'Carregando…',
		class: classe = ''
	}: { tipo?: 'spinner' | 'skeleton'; linhas?: number; rotulo?: string; class?: string } = $props();
</script>

<div role="status" aria-live="polite" class={classe}>
	{#if tipo === 'spinner'}
		<div class="flex items-center gap-3 text-sm text-ink-2">
			<span
				aria-hidden="true"
				class="size-5 animate-spin rounded-full border-2 border-line border-t-primary motion-reduce:animate-none"
			></span>
			{rotulo}
		</div>
	{:else}
		<span class="sr-only">{rotulo}</span>
		<div class="flex flex-col gap-3" aria-hidden="true">
			{#each { length: linhas } as _, i (i)}
				<div
					class={[
						'h-4 animate-pulse rounded-full bg-muted motion-reduce:animate-none',
						i === linhas - 1 && linhas > 1 ? 'w-2/3' : 'w-full'
					]}
				></div>
			{/each}
		</div>
	{/if}
</div>
