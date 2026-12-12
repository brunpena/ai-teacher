<script lang="ts">
	import simbolo from '#lib/assets/brand/aivo-simbolo.svg';

	// Símbolo aivo + nome em Jost Bold. O símbolo vem da pasta de identidade (nunca redesenhado).
	let { tamanho = 32, class: classe = '' }: { tamanho?: number; class?: string } = $props();
</script>

<span class={['inline-flex items-center gap-2.5', classe]}>
	<img src={simbolo} alt="" width={tamanho} height={tamanho} class="shrink-0" />
	<span
		class="font-display font-bold tracking-[-0.02em] text-ink"
		style:font-size="{Math.round(tamanho * 0.85)}px"
	>
		aivo
	</span>
</span>
