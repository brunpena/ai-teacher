<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { HTMLInputAttributes } from 'svelte/elements';
	import { CLASSE_DICA, idsDescricao } from './estilos-campo.ts';
	import Icone from './icone.svelte';

	/**
	 * Caixa de marcação com rótulo (ex.: aceite do termo de uso). Continua sendo o checkbox
	 * nativo (teclado, leitor de tela e formulário), só que desenhado com os tokens:
	 * borda `ink-2` desmarcada, fundo `primary` com check `primary-ink` marcada e um traço
	 * no estado `indeterminado` (ex.: "marcar todos" com parte marcada).
	 * O rótulo inteiro é clicável e tem 44px de altura de toque sem mudar o layout.
	 * O erro segue o padrão do Campo: texto `ink` com ícone `danger`.
	 */
	let {
		id,
		checked = $bindable(false),
		indeterminado = $bindable(false),
		erro = null,
		dica = null,
		class: classe = '',
		'aria-describedby': descricaoExtra = undefined,
		children,
		...resto
	}: Omit<HTMLInputAttributes, 'checked' | 'type'> & {
		id: string;
		checked?: boolean;
		/** Estado misto (nem marcado nem desmarcado). Volta a `false` quando o usuário clica. */
		indeterminado?: boolean;
		erro?: string | null;
		dica?: string | null;
		children: Snippet;
	} = $props();

	const idErro = $derived(`${id}-erro`);
	const idDica = $derived(`${id}-dica`);
	const mostraDica = $derived(Boolean(dica) && !erro);
</script>

<div class={['flex flex-col gap-1.5', classe]}>
	<label
		for={id}
		class="-my-3 flex cursor-pointer items-start gap-3 py-3 text-sm text-ink has-disabled:cursor-not-allowed has-disabled:text-ink-2"
	>
		<span class="relative mt-px grid size-5 shrink-0 place-items-center">
			<input
				{id}
				type="checkbox"
				bind:checked
				bind:indeterminate={indeterminado}
				aria-invalid={erro ? true : undefined}
				aria-describedby={idsDescricao(descricaoExtra, mostraDica && idDica, erro && idErro)}
				class={[
					'peer absolute inset-0 m-0 size-5 cursor-pointer appearance-none rounded-md border-2 bg-card',
					'transition-colors duration-150 ease-out',
					erro ? 'border-danger' : 'border-ink-2 hover:border-ink',
					'checked:border-primary checked:bg-primary checked:hover:border-primary-hover checked:hover:bg-primary-hover',
					'indeterminate:border-primary indeterminate:bg-primary',
					'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none',
					'disabled:cursor-not-allowed disabled:opacity-60'
				]}
				{...resto}
			/>
			<Icone
				nome="check"
				tamanho={14}
				class="pointer-events-none relative text-primary-ink opacity-0 peer-checked:opacity-100 peer-indeterminate:opacity-0"
			/>
			<Icone
				nome="menos"
				tamanho={14}
				class="pointer-events-none absolute text-primary-ink opacity-0 peer-indeterminate:opacity-100"
			/>
		</span>
		<span class="min-w-0">{@render children()}</span>
	</label>
	{#if mostraDica}
		<p id={idDica} class={[CLASSE_DICA, 'pl-8']}>{dica}</p>
	{/if}
	{#if erro}
		<p id={idErro} class="flex items-start gap-1.5 text-xs text-ink">
			<Icone nome="alerta" tamanho={14} class="mt-px shrink-0 text-danger" />
			{erro}
		</p>
	{/if}
</div>
