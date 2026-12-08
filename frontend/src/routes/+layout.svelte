<script lang="ts">
	import '@fontsource-variable/jost';
	import '#lib/styles/tokens.css';
	import favicon from '#lib/assets/favicon.svg';
	import { onMount } from 'svelte';
	import { storeTema } from '#store/store-tema.svelte.ts';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	onMount(() => storeTema.iniciar());
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
</svelte:head>

{@render children()}
