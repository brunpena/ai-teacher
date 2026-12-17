<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { HTMLSelectAttributes } from 'svelte/elements';
	import { classesControle, type DescricaoCampo } from './estilos-campo.ts';
	import Icone from './icone.svelte';
	import MolduraCampo from './moldura-campo.svelte';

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
</script>

<MolduraCampo {id} {rotulo} {dica} {erro} {descricaoExtra} class={classe}>
	{#snippet controle(d: DescricaoCampo)}
		<div class="group relative">
			<select
				{id}
				bind:value
				aria-invalid={d.invalido}
				aria-describedby={d.describedby}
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
	{/snippet}
</MolduraCampo>
