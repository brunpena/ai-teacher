<script lang="ts">
	import type { HTMLTextareaAttributes } from 'svelte/elements';
	import { CLASSE_DICA, CLASSE_ROTULO, classesControle, idsDescricao } from './estilos-campo.ts';
	import Icone from './icone.svelte';

	/**
	 * Área de texto com o visual do Campo. Redimensiona só na vertical, com altura mínima
	 * de 112px e máxima de 60% da tela (rola por dentro depois). Erro em texto `ink` com ícone `danger`.
	 */
	let {
		id,
		rotulo,
		dica = null,
		erro = null,
		value = $bindable(''),
		class: classe = '',
		'aria-describedby': descricaoExtra = undefined,
		...resto
	}: Omit<HTMLTextareaAttributes, 'value'> & {
		id: string;
		rotulo: string;
		dica?: string | null;
		erro?: string | null;
		value?: string;
	} = $props();

	const idErro = $derived(`${id}-erro`);
	const idDica = $derived(`${id}-dica`);
	const mostraDica = $derived(Boolean(dica) && !erro);
</script>

<div class={['flex flex-col gap-1.5', classe]}>
	<label for={id} class={CLASSE_ROTULO}>{rotulo}</label>
	<textarea
		{id}
		bind:value
		aria-invalid={erro ? true : undefined}
		aria-describedby={idsDescricao(descricaoExtra, mostraDica && idDica, erro && idErro)}
		class={[
			'block max-h-[60dvh] min-h-28 resize-y px-4 py-3 leading-relaxed disabled:resize-none',
			...classesControle(Boolean(erro))
		]}
		{...resto}></textarea>
	{#if mostraDica}
		<p id={idDica} class={CLASSE_DICA}>{dica}</p>
	{/if}
	{#if erro}
		<p id={idErro} class="flex items-start gap-1.5 text-xs text-ink">
			<Icone nome="alerta" tamanho={14} class="mt-px shrink-0 text-danger" />
			{erro}
		</p>
	{/if}
</div>
