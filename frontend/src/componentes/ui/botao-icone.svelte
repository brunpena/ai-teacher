<script lang="ts">
	import type { HTMLButtonAttributes } from 'svelte/elements';
	import Icone from './icone.svelte';
	import type { NomeIcone } from './icones.ts';

	// Ícone-botão circular de 40px (DESIGN.md, seção 7). `rotulo` vira o nome acessível.
	let {
		icone,
		rotulo,
		type = 'button',
		class: classe = '',
		...resto
	}: HTMLButtonAttributes & { icone: NomeIcone; rotulo: string } = $props();
</script>

<button
	{type}
	aria-label={rotulo}
	title={rotulo}
	class={[
		'grid size-10 place-items-center rounded-full border border-line bg-card text-ink-2',
		'transition-colors duration-150 ease-out hover:bg-muted hover:text-ink',
		'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none',
		classe
	]}
	{...resto}
>
	<Icone nome={icone} tamanho={18} />
</button>
