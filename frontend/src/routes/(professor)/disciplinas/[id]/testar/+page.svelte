<script lang="ts">
	import { onMount } from 'svelte';
	import ChatTutor from '#componentes/chat/chat-tutor.svelte';
	import AvisoTeste from '#componentes/chat/aviso-teste.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { useChat } from '#hooks/use-chat.svelte.ts';
	import { materiaisApi } from '#lib/api/materiais.ts';
	import { ErroApi } from '#lib/api-client.ts';
	import { storeToast } from '#store/store-toast.svelte.ts';
	import type { Fonte } from '#tipos/index.ts';
	import type { PageProps } from './$types';

	// UC-15, RF-24: o professor conversa com o tutor como um aluno faria, antes de liberar.
	// As conversas de teste não contam no limite diário nem no painel.
	let { data }: PageProps = $props();

	const disciplina = $derived(data.disciplina);
	// svelte-ignore state_referenced_locally
	const chat = useChat({ disciplinaId: data.disciplina.id, teste: true });

	const nomeTutor = $derived(data.tutor?.nome || disciplina.tutor_nome || 'Tutor');
	const bloqueio = $derived(
		disciplina.arquivada
			? 'Esta disciplina foi arquivada: as conversas ficam só para leitura.'
			: null
	);

	/** O professor pode abrir o PDF da fonte, na página citada. */
	async function abrirFonte(fonte: Fonte) {
		// A aba abre já no clique (senão o bloqueador de pop-up barra) e recebe o link depois
		const aba = window.open('', '_blank');
		if (aba) aba.opener = null;
		try {
			const { url } = await materiaisApi.urlDownload(disciplina.id, fonte.material_id);
			const destino = fonte.pagina !== null ? `${url}#page=${fonte.pagina}` : url;
			if (aba) aba.location.href = destino;
			else window.location.assign(destino);
		} catch (e) {
			aba?.close();
			storeToast.erro(e instanceof ErroApi ? e.mensagem : 'Não foi possível abrir o material.');
		}
	}

	onMount(() => {
		void chat.iniciar();
		return () => chat.cancelar();
	});
</script>

<!-- No mobile a conversa ocupa a tela: o título vai para a barra superior (MOBILE.md, seção 4) -->
<PageHeader titulo="Testar tutor" subtitulo={disciplina.nome} compacto />

<ChatTutor {chat} {nomeTutor} {bloqueio} rotuloAutor="Professor" onabrirfonte={abrirFonte}>
	{#snippet topo()}
		<AvisoTeste
			liberado={data.tutor?.liberado ?? disciplina.tutor_liberado}
			aviso={data.tutor?.aviso ?? null}
		/>
	{/snippet}
</ChatTutor>
