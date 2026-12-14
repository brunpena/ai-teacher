<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { HTMLInputAttributes } from 'svelte/elements';
	import Icone from './icone.svelte';

	/**
	 * Caixa de marcação com rótulo (ex.: aceite do termo de uso). Usa o checkbox nativo,
	 * pintado com `primary`, para manter teclado e leitor de tela. O erro segue o padrão do
	 * Campo: texto `ink` com ícone `danger`.
	 */
	let {
		id,
		checked = $bindable(false),
		erro = null,
		class: classe = '',
		children,
		...resto
	}: Omit<HTMLInputAttributes, 'checked' | 'type'> & {
		id: string;
		checked?: boolean;
		erro?: string | null;
		children: Snippet;
	} = $props();

	const idErro = $derived(`${id}-erro`);
</script>

<div class={['flex flex-col gap-1.5', classe]}>
	<label for={id} class="flex cursor-pointer items-start gap-3 text-sm text-ink">
		<input
			{id}
			type="checkbox"
			bind:checked
			aria-invalid={erro ? true : undefined}
			aria-describedby={erro ? idErro : undefined}
			class={[
				'mt-0.5 size-5 shrink-0 cursor-pointer rounded-md accent-primary',
				'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none',
				erro && 'outline outline-2 outline-danger'
			]}
			{...resto}
		/>
		<span>{@render children()}</span>
	</label>
	{#if erro}
		<p id={idErro} class="flex items-center gap-1.5 text-xs text-ink">
			<Icone nome="alerta" tamanho={14} class="text-danger" />
			{erro}
		</p>
	{/if}
</div>
