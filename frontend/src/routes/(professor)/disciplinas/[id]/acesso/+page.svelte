<script lang="ts">
	import CartaoAcesso from '#componentes/disciplinas/cartao-acesso.svelte';
	import ListaAlunos from '#componentes/disciplinas/lista-alunos.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import type { PageProps } from './$types';

	let { data, params }: PageProps = $props();
</script>

<div class="flex w-full max-w-3xl flex-col gap-3 md:gap-4">
	<PageHeader
		titulo="Acesso e alunos"
		subtitulo="Compartilhe o código e a senha com a turma e acompanhe quem entrou."
	/>
	{#key params.id}
		<CartaoAcesso disciplinaId={params.id} acessoInicial={data.acesso} />
		<ListaAlunos disciplinaId={params.id} alunosIniciais={data.alunos} />
	{/key}
</div>
