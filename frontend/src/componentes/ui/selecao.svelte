<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { HTMLSelectAttributes } from 'svelte/elements';

	/** Lista de opções nativa (`<select>`) com o mesmo visual do Campo: rótulo + controle em `muted`. */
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
	<select
		{id}
		bind:value
		class="h-12 w-full rounded-tile border border-transparent bg-muted px-4 text-[15px] text-ink transition-colors duration-150 ease-out focus-visible:border-primary focus-visible:bg-card focus-visible:ring-2 focus-visible:ring-primary/25 focus-visible:outline-none"
		{...resto}
	>
		{@render children()}
	</select>
</div>
