<script lang="ts">
	import CartaoAcesso from '#componentes/disciplinas/cartao-acesso.svelte';
	import ListaAlunos from '#componentes/disciplinas/lista-alunos.svelte';
	import type { PageProps } from './$types';

	let { data, params }: PageProps = $props();
</script>

<div class="mx-auto flex max-w-3xl flex-col gap-4">
	<div>
		<h1 class="font-display text-2xl font-bold tracking-[-0.02em] text-ink">Acesso e alunos</h1>
		<p class="mt-1 text-sm text-ink-2">
			Compartilhe o código e a senha com a turma e acompanhe quem entrou.
		</p>
	</div>
	{#key params.id}
		<CartaoAcesso disciplinaId={params.id} acessoInicial={data.acesso} />
		<ListaAlunos disciplinaId={params.id} alunosIniciais={data.alunos} />
	{/key}
</div>
