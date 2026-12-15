<script lang="ts">
	import FormularioTutor from '#componentes/disciplinas/formulario-tutor.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import type { PageProps } from './$types';

	let { data, params }: PageProps = $props();
</script>

<div class="flex w-full max-w-3xl flex-col gap-3 md:gap-4">
	<PageHeader
		titulo="Tutor"
		subtitulo="Defina como o tutor explica. A mudança vale para a próxima mensagem de qualquer aluno."
	/>
	{#key params.id}
		<FormularioTutor disciplinaId={params.id} tutorInicial={data.tutor} />
	{/key}
</div>
