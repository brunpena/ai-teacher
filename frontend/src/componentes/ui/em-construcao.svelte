<script lang="ts">
	import type { Snippet } from 'svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import EstadoVazio from './estado-vazio.svelte';

	// Conteúdo provisório de uma rota que ainda não foi construída: PageHeader + estado vazio.
	// Vai dentro do AppShell (as áreas logadas já o montam no +layout.svelte).
	let { titulo, descricao, acoes }: { titulo: string; descricao: string; acoes?: Snippet } =
		$props();
</script>

<PageHeader {titulo} subtitulo={descricao} {acoes} />

<EstadoVazio
	class="flex-1"
	titulo="Em construção"
	descricao="Esta área ainda está sendo preparada."
/>
