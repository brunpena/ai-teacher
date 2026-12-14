<script lang="ts">
	import CredenciaisDisciplina from '#componentes/escola/credenciais-disciplina.svelte';
	import FormularioDisciplina from '#componentes/escola/formulario-disciplina.svelte';
	import ListaDisciplinasAdmin from '#componentes/escola/lista-disciplinas-admin.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { Botao, Modal } from '#componentes/ui/index.ts';
	import { useDisciplinasAdmin } from '#hooks/use-disciplinas-admin.svelte.ts';
	import type { DisciplinaCriada, DisciplinaCriar } from '#tipos/index.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	const lista = useDisciplinasAdmin(() => data.disciplinas);

	let criando = $state(false);
	let criada = $state<DisciplinaCriada | null>(null);

	async function criar(dados: DisciplinaCriar): Promise<boolean> {
		const resultado = await lista.criar(dados);
		if (!resultado) return false;
		criando = false;
		criada = resultado;
		return true;
	}
</script>

<PageHeader titulo="Disciplinas" subtitulo="Crie, edite e arquive as disciplinas da escola.">
	{#snippet acoes()}
		<Botao onclick={() => (criando = true)}>Nova disciplina</Botao>
	{/snippet}
</PageHeader>

<ListaDisciplinasAdmin
	disciplinas={lista.disciplinas}
	ocupado={lista.ocupado}
	onarquivar={lista.arquivar}
	ondesarquivar={lista.desarquivar}
/>

<Modal bind:aberto={criando} titulo="Nova disciplina">
	<FormularioDisciplina
		idBase="nova-disciplina"
		rotuloEnviar="Criar disciplina"
		salvando={lista.salvando}
		onenviar={criar}
	/>
</Modal>

<CredenciaisDisciplina disciplina={criada} onfechar={() => (criada = null)} />
