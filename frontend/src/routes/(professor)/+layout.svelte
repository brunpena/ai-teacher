<script lang="ts">
	import AppShell from '#componentes/layout/app-shell.svelte';
	import { ITENS_POR_PAPEL } from '#lib/navegacao.ts';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();
</script>

<AppShell itens={ITENS_POR_PAPEL.professor}>
	{@render children()}
</AppShell>
