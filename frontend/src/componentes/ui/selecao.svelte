<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { HTMLSelectAttributes } from 'svelte/elements';
	import { CLASSE_DICA, CLASSE_ROTULO, classesControle, idsDescricao } from './estilos-campo.ts';
	import Icone from './icone.svelte';

	/**
	 * Lista de opções nativa (`<select>`) com o visual do Campo: rótulo + controle em `muted`,
	 * seta própria (chevron `ink-2`) no lugar da do navegador e lista aberta no tema da página
	 * (o `color-scheme` vem do tokens.css). `dica` e `erro` seguem o padrão do Campo.
	 */
	let {
		id,
		rotulo,
		dica = null,
		erro = null,
		value = $bindable(''),
		class: classe = '',
		'aria-describedby': descricaoExtra = undefined,
		children,
		...resto
	}: Omit<HTMLSelectAttributes, 'value'> & {
		id: string;
		rotulo: string;
		dica?: string | null;
		erro?: string | null;
		value?: string;
		children: Snippet;
	} = $props();

	const idErro = $derived(`${id}-erro`);
	const idDica = $derived(`${id}-dica`);
	const mostraDica = $derived(Boolean(dica) && !erro);
</script>

<div class={['flex flex-col gap-1.5', classe]}>
	<label for={id} class={CLASSE_ROTULO}>{rotulo}</label>
	<div class="group relative">
		<select
			{id}
			bind:value
			aria-invalid={erro ? true : undefined}
			aria-describedby={idsDescricao(descricaoExtra, mostraDica && idDica, erro && idErro)}
			class={[
				'h-12 cursor-pointer appearance-none truncate py-0 pr-11 pl-4 font-medium',
				...classesControle(Boolean(erro), { editavel: false }),
				'[&_optgroup]:bg-card-raised [&_optgroup]:text-ink-2 [&_option]:bg-card-raised [&_option]:text-ink'
			]}
			{...resto}
		>
			{@render children()}
		</select>
		<span
			aria-hidden="true"
			class={[
				'pointer-events-none absolute inset-y-0 right-3 grid place-items-center transition-colors duration-150 ease-out',
				resto.disabled ? 'text-ink-3' : 'text-ink-2 group-focus-within:text-primary'
			]}
		>
			<Icone nome="chevron-baixo" tamanho={18} />
		</span>
	</div>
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
