<script lang="ts">
	import AvisoSemMaterial from '#componentes/materiais/aviso-sem-material.svelte';
	import SecaoAcervo from '#componentes/materiais/secao-acervo.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
</script>

<SecaoAcervo
	disciplinaId={data.disciplinaId}
	materiais={data.materiais}
	falhou={data.falhou}
	destino="tutor"
	titulo="Material do tutor"
	subtitulo="Os arquivos que alimentam o tutor. O tutor só responde com o que estiver aqui."
	vazio="Envie slides e apostilas, ou traga do acervo as listas e provas antigas que você já enviou."
>
	{#snippet avisos(temPronto: boolean)}
		{#if !temPronto}<AvisoSemMaterial />{/if}
	{/snippet}
</SecaoAcervo>
