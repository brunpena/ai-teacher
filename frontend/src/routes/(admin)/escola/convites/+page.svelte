<script lang="ts">
	import FormularioConvite from '#componentes/escola/formulario-convite.svelte';
	import ListaConvites from '#componentes/escola/lista-convites.svelte';
	import ResultadoConvites from '#componentes/escola/resultado-convites.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { useConvites } from '#hooks/use-convites.svelte.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	const convites = useConvites(() => data.convites);
</script>

<PageHeader
	titulo="Convites"
	subtitulo="Convide professores e alunos por e-mail e acompanhe quem já aceitou."
/>

<div class="grid items-start gap-3 md:gap-4 lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
	<div class="flex flex-col gap-3 md:gap-4">
		<FormularioConvite enviando={convites.enviando} onenviar={convites.convidar} />
		{#if convites.resultado}
			<ResultadoConvites resultado={convites.resultado} onfechar={convites.limparResultado} />
		{/if}
	</div>
	<ListaConvites
		convites={convites.convites}
		reenviando={convites.reenviando}
		onreenviar={convites.reenviar}
	/>
</div>
