<script lang="ts">
	import AppShell from '#componentes/layout/app-shell.svelte';
	import { ITENS_SUPERADMIN } from '#lib/navegacao.ts';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();
</script>

<AppShell itens={ITENS_SUPERADMIN}>
	{@render children()}
</AppShell>
