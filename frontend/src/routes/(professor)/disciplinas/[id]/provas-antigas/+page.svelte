<script lang="ts">
	import SecaoAcervo from '#componentes/materiais/secao-acervo.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
</script>

<SecaoAcervo
	disciplinaId={data.disciplinaId}
	materiais={data.materiais}
	falhou={data.falhou}
	destino="provas_antigas"
	titulo="Provas antigas"
	subtitulo="Seu acervo de provas. Ligue ao tutor para ele usar as questões como referência. Os alunos só veem as que você liberar."
	vazio="Envie suas provas antigas para facilitar a montagem do material do tutor."
/>
