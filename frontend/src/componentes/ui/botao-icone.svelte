<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import type { HTMLButtonAttributes } from 'svelte/elements';
	import Icone from './icone.svelte';
	import type { NomeIcone } from './icones.ts';

	// Ícone-botão circular de 40px (DESIGN.md, seção 7). `rotulo` vira o nome acessível.
	// No mobile cresce para 44px (alvo de toque); do `md` para cima fica em 40px.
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
	class={cn(
		'grid size-11 shrink-0 place-items-center rounded-full border border-line bg-card text-ink-2 md:size-10',
		'transition-colors duration-150 ease-out hover:bg-muted hover:text-ink',
		'disabled:cursor-not-allowed disabled:opacity-50 disabled:hover:bg-card disabled:hover:text-ink-2',
		'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none',
		classe
	)}
	{...resto}
>
	<Icone nome={icone} tamanho={18} />
</button>
