<script lang="ts">
	import FormularioTutor from '#componentes/disciplinas/formulario-tutor.svelte';
	import type { PageProps } from './$types';

	let { data, params }: PageProps = $props();
</script>

<div class="mx-auto flex max-w-3xl flex-col gap-4">
	<div>
		<h1 class="font-display text-2xl font-bold tracking-[-0.02em] text-ink">Tutor</h1>
		<p class="mt-1 text-sm text-ink-2">
			Defina como o tutor explica. A mudança vale para a próxima mensagem de qualquer aluno.
		</p>
	</div>
	{#key params.id}
		<FormularioTutor disciplinaId={params.id} tutorInicial={data.tutor} />
	{/key}
</div>
