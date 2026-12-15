<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { HTMLSelectAttributes } from 'svelte/elements';
	import Icone from './icone.svelte';

	/**
	 * Lista de opções nativa (`<select>`) com o visual do Campo: rótulo + controle em `muted`,
	 * seta própria (chevron `ink-2`) no lugar da do navegador e lista aberta no tema da página.
	 */
	let {
		id,
		rotulo,
		value = $bindable(''),
		class: classe = '',
		children,
		...resto
	}: Omit<HTMLSelectAttributes, 'value'> & {
		id: string;
		rotulo: string;
		value?: string;
		children: Snippet;
	} = $props();
</script>

<div class={['flex flex-col gap-1.5', classe]}>
	<label for={id} class="text-sm font-medium text-ink">{rotulo}</label>
	<div class="group relative">
		<select
			{id}
			bind:value
			class={[
				'h-12 w-full cursor-pointer appearance-none rounded-tile border border-transparent bg-muted py-0 pr-11 pl-4 text-[15px] font-medium text-ink',
				'scheme-light dark:scheme-dark',
				'transition-colors duration-150 ease-out hover:border-line',
				'focus-visible:border-primary focus-visible:bg-card focus-visible:ring-2 focus-visible:ring-primary/25 focus-visible:outline-none',
				'disabled:cursor-not-allowed disabled:opacity-60',
				'[&>option]:bg-card-raised [&>option]:text-ink'
			]}
			{...resto}
		>
			{@render children()}
		</select>
		<span
			class="pointer-events-none absolute inset-y-0 right-3 grid place-items-center text-ink-2 transition-colors duration-150 ease-out group-focus-within:text-primary"
		>
			<Icone nome="chevron-baixo" tamanho={18} />
		</span>
	</div>
</div>
