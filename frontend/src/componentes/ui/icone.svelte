<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import { CAMINHOS, type NomeIcone } from './icones.ts';

	let {
		nome,
		tamanho = 20,
		class: classe = ''
	}: { nome: NomeIcone; tamanho?: number; class?: string } = $props();
</script>

<svg
	aria-hidden="true"
	width={tamanho}
	height={tamanho}
	viewBox="0 0 24 24"
	fill="none"
	stroke="currentColor"
	stroke-width="1.8"
	stroke-linecap="round"
	stroke-linejoin="round"
	class={cn('shrink-0', classe)}
>
	<path d={CAMINHOS[nome]} />
</svg>
