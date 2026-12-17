<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import Icone from './icone.svelte';
	import MotivoMarca from './motivo-marca.svelte';
	// Estado vazio com o motivo ✦ (DESIGN.md, seção 7: o ✦ só aparece em estados vazios,
	// onboarding e card de destaque).
	let {
		titulo,
		descricao,
		class: classe = ''
	}: { titulo: string; descricao: string; class?: string } = $props();
</script>

<section
	class={cn(
		'relative flex flex-col items-center justify-center overflow-hidden rounded-card border border-line bg-card px-5 py-8 text-center shadow-card sm:p-8',
		classe
	)}
>
	<MotivoMarca />
	<span
		aria-hidden="true"
		class="relative grid size-12 place-items-center rounded-tile bg-primary-soft text-primary-soft-ink"
	>
		<Icone nome="marca" tamanho={20} />
	</span>
	<p
		class="relative mt-4 font-display text-[17px] font-bold tracking-[-0.01em] text-balance text-ink"
	>
		{titulo}
	</p>
	<p class="relative mt-1 max-w-sm text-sm text-pretty text-ink-2">{descricao}</p>
</section>
