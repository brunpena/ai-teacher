<script lang="ts">
	import { cn } from '#lib/classes.ts';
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
	<span aria-hidden="true" class="absolute top-6 left-8 text-3xl text-chart-3 opacity-40">✦</span>
	<span aria-hidden="true" class="absolute right-10 bottom-8 text-5xl text-chart-3 opacity-30">
		✦
	</span>
	<span
		aria-hidden="true"
		class="grid size-12 place-items-center rounded-tile bg-primary-soft text-xl text-primary-soft-ink"
	>
		✦
	</span>
	<p
		class="relative mt-4 font-display text-[17px] font-bold tracking-[-0.01em] text-balance text-ink"
	>
		{titulo}
	</p>
	<p class="relative mt-1 max-w-sm text-sm text-pretty text-ink-2">{descricao}</p>
</section>
