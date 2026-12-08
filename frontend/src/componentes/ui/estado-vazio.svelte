<script lang="ts">
	// Estado vazio com o motivo ✦ (DESIGN.md, seção 7: o ✦ só aparece em estados vazios,
	// onboarding e card de destaque).
	let {
		titulo,
		descricao,
		class: classe = ''
	}: { titulo: string; descricao: string; class?: string } = $props();
</script>

<section
	class={[
		'relative flex flex-col items-center justify-center overflow-hidden rounded-card border border-line bg-card p-8 text-center shadow-card',
		classe
	]}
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
	<p class="mt-4 text-[15px] font-semibold text-ink">{titulo}</p>
	<p class="mt-1 max-w-sm text-sm text-ink-2">{descricao}</p>
</section>
