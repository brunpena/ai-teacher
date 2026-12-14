<script lang="ts">
	import ListaMembros from '#componentes/escola/lista-membros.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { Botao } from '#componentes/ui/index.ts';
	import { useMembros } from '#hooks/use-membros.svelte.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	const membros = useMembros(() => data.membros);
</script>

<PageHeader titulo="Membros" subtitulo="Professores e alunos da escola.">
	{#snippet acoes()}
		<Botao href="/escola/convites" seta>Convidar</Botao>
	{/snippet}
</PageHeader>

<ListaMembros
	membros={membros.membros}
	usuarioAtualId={data.sessao.usuarioId}
	ocupado={membros.ocupado}
	ondesativar={membros.desativar}
	onreativar={membros.reativar}
/>
