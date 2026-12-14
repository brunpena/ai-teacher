<script lang="ts">
	import { invalidateAll } from '$app/navigation';
	import ListaEscolas from '#componentes/superadmin/lista-escolas.svelte';
	import ModalCadastrarEscola from '#componentes/superadmin/modal-cadastrar-escola.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { Botao } from '#componentes/ui/index.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
	let modalAberto = $state(false);
</script>

<PageHeader
	titulo="Escolas"
	subtitulo="Escolas da plataforma e a situação do primeiro admin de cada uma."
>
	{#snippet acoes()}
		<Botao onclick={() => (modalAberto = true)}>Cadastrar escola</Botao>
	{/snippet}
</PageHeader>

<ListaEscolas escolas={data.escolas} />

<ModalCadastrarEscola bind:aberto={modalAberto} onCadastrada={() => invalidateAll()} />
