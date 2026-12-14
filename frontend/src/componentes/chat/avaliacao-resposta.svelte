<script lang="ts">
	import Icone from '#componentes/ui/icone.svelte';

	/**
	 * Útil / não útil (UC-20, RF-33). Mostra o voto atual com `aria-pressed`; pode trocar.
	 */
	let {
		valor,
		desabilitado = false,
		onavaliar
	}: {
		valor: number | null;
		desabilitado?: boolean;
		onavaliar: (valor: 1 | -1) => void;
	} = $props();

	const opcoes = [
		{ v: 1 as const, rotulo: 'Resposta útil', icone: 'polegar-cima' as const },
		{ v: -1 as const, rotulo: 'Resposta não útil', icone: 'polegar-baixo' as const }
	];
</script>

<div role="group" aria-label="Avaliar resposta" class="flex items-center gap-1">
	{#each opcoes as opcao (opcao.v)}
		{@const marcado = valor === opcao.v}
		<button
			type="button"
			aria-pressed={marcado}
			aria-label={opcao.rotulo}
			title={opcao.rotulo}
			disabled={desabilitado}
			onclick={() => onavaliar(opcao.v)}
			class={[
				'grid size-8 place-items-center rounded-full transition-colors duration-150 ease-out',
				'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none',
				'disabled:cursor-not-allowed disabled:opacity-60',
				marcado
					? 'bg-primary-soft text-primary-soft-ink'
					: 'text-ink-2 hover:bg-muted hover:text-ink'
			]}
		>
			<Icone nome={opcao.icone} tamanho={16} />
		</button>
	{/each}
</div>
