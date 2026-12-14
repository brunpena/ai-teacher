<script lang="ts">
	import type { HTMLTextareaAttributes } from 'svelte/elements';
	import Icone from './icone.svelte';

	/** Área de texto com o visual do Campo. Erro em texto `ink` com ícone `danger`. */
	let {
		id,
		rotulo,
		dica = null,
		erro = null,
		value = $bindable(''),
		class: classe = '',
		...resto
	}: Omit<HTMLTextareaAttributes, 'value'> & {
		id: string;
		rotulo: string;
		dica?: string | null;
		erro?: string | null;
		value?: string;
	} = $props();

	const idErro = $derived(`${id}-erro`);
</script>

<div class={['flex flex-col gap-1.5', classe]}>
	<label for={id} class="text-sm font-medium text-ink">{rotulo}</label>
	<textarea
		{id}
		bind:value
		aria-invalid={erro ? true : undefined}
		aria-describedby={erro ? idErro : undefined}
		class={[
			'min-h-28 w-full resize-y rounded-tile border bg-muted px-4 py-3 text-[15px] text-ink placeholder:text-ink-3',
			'transition-colors duration-150 ease-out',
			'focus-visible:border-primary focus-visible:bg-card focus-visible:ring-2 focus-visible:ring-primary/25 focus-visible:outline-none',
			erro ? 'border-danger' : 'border-transparent'
		]}
		{...resto}></textarea>
	{#if dica && !erro}
		<p class="text-xs text-ink-2">{dica}</p>
	{/if}
	{#if erro}
		<p id={idErro} class="flex items-center gap-1.5 text-xs text-ink">
			<Icone nome="alerta" tamanho={14} class="text-danger" />
			{erro}
		</p>
	{/if}
</div>
