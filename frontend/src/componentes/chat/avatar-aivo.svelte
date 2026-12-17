<script lang="ts">
	import simbolo from '#lib/assets/brand/aivo-simbolo.svg';
	import Icone from '#componentes/ui/icone.svelte';

	/**
	 * Rosto do aivo no painel ao lado das listas (UC-27). Por enquanto é o símbolo da marca
	 * num tile branco com borda `line`; a "cara" do personagem entra aqui quando estiver
	 * pronta, sem mudar quem usa o componente. Enquanto o tutor pensa, o ✦ pulsa
	 * (DESIGN.md, seção 6), parado com `prefers-reduced-motion`.
	 */
	let {
		tamanho = 44,
		pensando = false,
		class: classe = ''
	}: { tamanho?: number; pensando?: boolean; class?: string } = $props();
</script>

<span
	class={['relative inline-grid shrink-0 place-items-center', classe]}
	style:width="{tamanho}px"
	style:height="{tamanho}px"
	aria-hidden="true"
>
	<span class="absolute inset-0 rounded-tile border border-line bg-card shadow-card"></span>
	<img
		src={simbolo}
		alt=""
		class="relative"
		width={Math.round(tamanho * 0.66)}
		height={Math.round(tamanho * 0.66)}
	/>
	{#if pensando}
		<Icone
			nome="marca"
			tamanho={12}
			class="absolute -top-1 -right-1 text-primary motion-safe:animate-pulse"
		/>
	{/if}
</span>
