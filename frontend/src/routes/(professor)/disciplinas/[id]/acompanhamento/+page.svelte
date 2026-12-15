<script lang="ts">
	import SecaoAcervo from '#componentes/materiais/secao-acervo.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
</script>

<SecaoAcervo
	disciplinaId={data.disciplinaId}
	materiais={data.materiais}
	falhou={data.falhou}
	destino="acompanhamento"
	titulo="Materiais de acompanhamento"
	subtitulo="Arquivos que os alunos veem e baixam para estudar: resumos, apostilas, slides."
	vazio="Envie um material ou traga um que já está no acervo."
/>
