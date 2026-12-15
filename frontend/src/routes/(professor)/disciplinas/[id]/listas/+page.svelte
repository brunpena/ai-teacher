<script lang="ts">
	import SecaoAcervo from '#componentes/materiais/secao-acervo.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
</script>

<SecaoAcervo
	disciplinaId={data.disciplinaId}
	materiais={data.materiais}
	falhou={data.falhou}
	destino="listas"
	titulo="Listas de exercícios"
	subtitulo="As listas que os alunos veem e resolvem com o aivo ao lado. Ligue ao tutor para ele conhecer as questões."
	vazio="Envie a primeira lista ou traga uma que já está no acervo."
/>
