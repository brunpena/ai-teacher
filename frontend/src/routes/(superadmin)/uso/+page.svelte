<script lang="ts">
	import ListaUsoEscolas from '#componentes/superadmin/lista-uso-escolas.svelte';
	import ResumoUso from '#componentes/superadmin/resumo-uso.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { Abas, Aviso, type ItemAba } from '#componentes/ui/index.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	const abas: ItemAba[] = $derived(
		data.periodos.map((dias) => ({
			rotulo: `Últimos ${dias} dias`,
			href: `/uso?dias=${dias}`
		}))
	);
</script>

<PageHeader titulo="Uso e custo" subtitulo="Tokens de IA e alunos ativos de cada escola.">
	{#snippet acoes()}
		<Abas itens={abas} ativo={`/uso?dias=${data.dias}`} rotulo="Período do uso" />
	{/snippet}
</PageHeader>

{#if data.falhou || !data.uso}
	<Aviso>Não foi possível carregar o uso agora. Atualize a página para tentar de novo.</Aviso>
{:else}
	<ResumoUso uso={data.uso} />
	<ListaUsoEscolas uso={data.uso} />
{/if}
