<script lang="ts">
	import { onMount } from 'svelte';
	import ChatTutor from '#componentes/chat/chat-tutor.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { Badge } from '#componentes/ui/index.ts';
	import { useChat } from '#hooks/use-chat.svelte.ts';
	import type { PageProps } from './$types';

	// UC-18 a UC-21: conversa do aluno com o tutor da disciplina.
	let { data }: PageProps = $props();

	const disciplina = $derived(data.disciplina);
	// O id da rota não muda sem recarregar a página: o hook é criado uma vez
	// svelte-ignore state_referenced_locally
	const chat = useChat({ disciplinaId: data.disciplina.id });

	const nomeTutor = $derived(disciplina.tutor_nome ?? 'Tutor');
	// RN-11: arquivada é só leitura · RN-10: tutor só com material pronto
	const bloqueio = $derived(
		disciplina.arquivada
			? 'Esta disciplina foi arquivada: você pode ler as conversas, mas não enviar perguntas.'
			: !disciplina.tutor_liberado
				? 'O tutor ainda não foi liberado: o professor precisa publicar o material da disciplina.'
				: null
	);

	onMount(() => {
		void chat.iniciar();
		return () => chat.cancelar();
	});
</script>

<PageHeader
	titulo={disciplina.nome}
	subtitulo={[disciplina.codigo, disciplina.periodo].filter(Boolean).join(' · ') ||
		'Converse com o tutor da disciplina.'}
>
	{#snippet acoes()}
		{#if disciplina.arquivada}
			<Badge>Arquivada</Badge>
		{/if}
	{/snippet}
</PageHeader>

<ChatTutor {chat} {nomeTutor} {bloqueio} />
