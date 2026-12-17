<script lang="ts">
	import type { HTMLTextareaAttributes } from 'svelte/elements';
	import { classesControle, type DescricaoCampo } from './estilos-campo.ts';
	import MolduraCampo from './moldura-campo.svelte';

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
</script>

<MolduraCampo {id} {rotulo} {dica} {erro} {descricaoExtra} class={classe}>
	{#snippet controle(d: DescricaoCampo)}
		<textarea
			{id}
			bind:value
			aria-invalid={d.invalido}
			aria-describedby={d.describedby}
			class={[
				'block max-h-[60dvh] min-h-28 resize-y px-4 py-3 leading-relaxed disabled:resize-none',
				...classesControle(Boolean(erro))
			]}
			{...resto}></textarea>
	{/snippet}
</MolduraCampo>
