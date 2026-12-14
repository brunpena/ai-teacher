<script lang="ts">
	import AppShell from '#componentes/layout/app-shell.svelte';
	import { ITENS_POR_PAPEL, ITENS_SUPERADMIN } from '#lib/navegacao.ts';
	import type { LayoutProps } from './$types';

	let { data, children }: LayoutProps = $props();

	// Mesma navegação da área do papel; superadmin sem escola usa o painel global
	const itens = $derived(data.sessao.papel ? ITENS_POR_PAPEL[data.sessao.papel] : ITENS_SUPERADMIN);
</script>

<AppShell {itens}>
	{@render children()}
</AppShell>
