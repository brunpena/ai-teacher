<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import ChatTutor from '#componentes/chat/chat-tutor.svelte';
	import { useChat } from '#hooks/use-chat.svelte.ts';
	import { bloqueioDoChat } from '#lib/disciplinas-aluno.ts';
	import type { Fonte } from '#tipos/index.ts';
	import type { PageProps } from './$types';

	// UC-18 a UC-21: conversa do aluno com o tutor da disciplina (cabeçalho e abas no layout).
	let { data }: PageProps = $props();

	const disciplina = $derived(data.disciplina);
	// O id da rota não muda sem recarregar a página: o hook é criado uma vez
	// svelte-ignore state_referenced_locally
	const chat = useChat({ disciplinaId: data.disciplina.id });

	const nomeTutor = $derived(disciplina.tutor_nome ?? 'Tutor');
	const bloqueio = $derived(bloqueioDoChat(disciplina));

	// UC-19, RF-36: a fonte abre no leitor do app, na página citada. O aluno só abre arquivo
	// publicado (RN-19): fonte de material que está só no tutor fica como texto, sem link.
	const publicados = $derived(new Set(data.publicados.map((m) => m.id)));
	const podeAbrirFonte = (fonte: Fonte) => publicados.has(fonte.material_id);

	function abrirFonte(fonte: Fonte) {
		const pagina = fonte.pagina !== null ? `?pagina=${fonte.pagina}` : '';
		void goto(`/minhas-disciplinas/${disciplina.id}/arquivos/${fonte.material_id}${pagina}`);
	}

	onMount(() => {
		void chat.iniciar();
		return () => chat.cancelar();
	});
</script>

<ChatTutor {chat} {nomeTutor} {bloqueio} onabrirfonte={abrirFonte} {podeAbrirFonte} />
