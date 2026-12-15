<script lang="ts">
	import ListaArquivos from '#componentes/aluno/lista-arquivos.svelte';
	import type { PageProps } from './$types';

	// UC-26: arquivos que o professor publicou nesta aba (a lista vem do layout).
	let { data }: PageProps = $props();
</script>

<ListaArquivos
	disciplinaId={data.disciplina.id}
	arquivos={data.publicados}
	secao="acompanhamento"
	falhou={data.publicadosFalhou}
/>
