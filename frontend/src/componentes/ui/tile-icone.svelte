<script lang="ts" module>
	export type TomTile = 'neutro' | 'primary' | 'lavender' | 'accent';
</script>

<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import type { Snippet } from 'svelte';
	import Icone from './icone.svelte';
	import type { NomeIcone } from './icones.ts';

	/**
	 * Ícone num quadrado de raio `tile` (DESIGN.md, seção 7: StatCard, ListCard, estados vazios).
	 * `tom` escolhe o fundo tintado; sem `icone`, mostra o conteúdo (ex.: o ✦).
	 */
	let {
		icone = null,
		tom = 'neutro',
		tamanho = 'md',
		class: classe = '',
		children
	}: {
		icone?: NomeIcone | null;
		tom?: TomTile;
		/** sm: 36px · md: 40px · lg: 48px */
		tamanho?: 'sm' | 'md' | 'lg';
		class?: string;
		children?: Snippet;
	} = $props();

	const tons: Record<TomTile, string> = {
		neutro: 'bg-muted text-ink-2',
		primary: 'bg-primary-soft text-primary-soft-ink',
		lavender: 'bg-lavender-soft text-primary-soft-ink',
		accent: 'bg-accent-soft text-accent-soft-ink'
	};
	const tamanhos = { sm: 'size-9', md: 'size-10', lg: 'size-12 text-xl' };
	const icones = { sm: 18, md: 20, lg: 22 };
</script>

<span
	aria-hidden="true"
	class={cn('grid shrink-0 place-items-center rounded-tile', tamanhos[tamanho], tons[tom], classe)}
>
	{#if icone}
		<Icone nome={icone} tamanho={icones[tamanho]} />
	{:else if children}
		{@render children()}
	{/if}
</span>
