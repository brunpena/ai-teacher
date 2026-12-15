<script lang="ts">
	import { onMount, tick } from 'svelte';
	import { page } from '$app/state';
	import { MediaQuery } from 'svelte/reactivity';
	import VisualizadorArquivo from '#componentes/aluno/visualizador-arquivo.svelte';
	import AvatarLivro from '#componentes/chat/avatar-livro.svelte';
	import ChatLateral from '#componentes/chat/chat-lateral.svelte';
	import { Botao, Icone } from '#componentes/ui/index.ts';
	import { useChat } from '#hooks/use-chat.svelte.ts';
	import { bloqueioDoChat } from '#lib/disciplinas-aluno.ts';
	import { ROTA_SECAO_ALUNO } from '#lib/materiais.ts';
	import { storeNavegacaoMobile as nav } from '#store/store-navegacao-mobile.svelte.ts';
	import type { PageProps } from './$types';

	/**
	 * Lista ou material aberto com o aivo no canto (UC-26, UC-27). A página mostra só o
	 * documento, abaixo do "Voltar". O livro fica por cima, no canto inferior direito: clicar
	 * abre o chat flutuando sobre o documento (no computador) ou numa folha de baixo (no
	 * celular), nunca em tela dividida. A conversa fica ligada ao arquivo: voltar a ele retoma
	 * a mesma conversa.
	 */
	let { data }: PageProps = $props();

	const disciplina = $derived(data.disciplina);
	const arquivo = $derived(data.arquivo);
	const nomeTutor = $derived(disciplina.tutor_nome ?? 'aivo');
	const bloqueio = $derived(bloqueioDoChat(disciplina));
	const largo = new MediaQuery('min-width: 768px');
	// Página citada quando o aluno chega pela fonte de uma resposta (`?pagina=`, RF-36)
	const pagina = $derived.by(() => {
		const n = Number(page.url.searchParams.get('pagina'));
		return Number.isInteger(n) && n > 0 ? n : null;
	});
	// Volta para a aba de onde o aluno veio (`?de=`) ou para a primeira em que o arquivo está
	const voltar = $derived.by(() => {
		const rotas = Object.values(ROTA_SECAO_ALUNO);
		const de = page.url.searchParams.get('de');
		const rota = de && rotas.includes(de) ? de : ROTA_SECAO_ALUNO[arquivo.secoes[0]];
		return `/minhas-disciplinas/${disciplina.id}/${rota}`;
	});

	// O arquivo não muda sem trocar de página (o componente é recriado): o hook é criado uma vez
	// svelte-ignore state_referenced_locally
	const chat = useChat({ disciplinaId: data.disciplina.id, materialId: data.arquivo.id });
	// Começa fechado: o documento ocupa a tela e o livro espera no canto
	let aberto = $state(false);
	let botaoLivro = $state<HTMLButtonElement>();

	const sugestoes = $derived(
		arquivo.secoes.includes('listas') || arquivo.secoes.includes('provas_antigas')
			? ['Como eu começo a questão 1?', 'Que conteúdo preciso revisar para esta lista?']
			: ['Me explica o resumo deste material.', 'Quais são os pontos mais importantes aqui?']
	);

	async function fechar() {
		aberto = false;
		await tick();
		botaoLivro?.focus();
	}

	// Celular: a folha é um <dialog> nativo, como os outros modais (foco preso, Esc fecha,
	// página inerte por trás e o foco volta ao botão que a abriu)
	let folha = $state<HTMLDialogElement>();
	const folhaAberta = $derived(aberto && !largo.current);
	const flutuanteAberto = $derived(aberto && largo.current);

	$effect(() => {
		if (!folha) return;
		if (folhaAberta && !folha.open) folha.showModal();
		else if (!folhaAberta && folha.open) folha.close();
	});

	// Sem o cabeçalho da disciplina, o título do arquivo vai para a aba e a barra do celular
	$effect(() => {
		const titulo = arquivo.titulo;
		nav.titulo = titulo;
		nav.tituloFixo = true;
		return () => {
			if (nav.titulo === titulo) nav.titulo = null;
			nav.tituloFixo = false;
		};
	});

	onMount(() => {
		void chat.iniciar();
		return () => chat.cancelar();
	});
</script>

<svelte:head>
	<title>{arquivo.titulo} · {disciplina.nome} · aivo</title>
</svelte:head>

<h1 class="sr-only">{arquivo.titulo}</h1>

<div class="flex flex-col gap-3">
	<div>
		<Botao variante="ghost" href={voltar}>
			<Icone nome="seta-direita" tamanho={18} class="rotate-180" />
			Voltar
		</Botao>
	</div>

	<!-- No celular o documento fica mais alto (a barra de cima já mostra o título) -->
	<div class="relative h-[calc(100dvh-8.5rem)] min-h-[24rem] md:h-[calc(100dvh-10rem)]">
		<VisualizadorArquivo disciplinaId={disciplina.id} {arquivo} {pagina} />

		<!-- Computador: o chat flutua sobre o documento, a partir do canto do livro (direita) -->
		{#if flutuanteAberto}
			<div
				role="dialog"
				aria-label="Chat com o {nomeTutor}"
				tabindex="-1"
				onkeydown={(e) => {
					if (e.key === 'Escape') void fechar();
				}}
				class="absolute right-4 bottom-4 z-20 h-[min(40rem,calc(100%-2rem))] w-[min(26rem,calc(100%-2rem))] origin-bottom-right rounded-card shadow-card-hover motion-safe:animate-[chat-surgir_200ms_ease-out]"
			>
				<ChatLateral
					{chat}
					{nomeTutor}
					tituloArquivo={arquivo.titulo}
					tutorConhece={arquivo.tutor_conhece}
					{bloqueio}
					{sugestoes}
					onfechar={() => void fechar()}
				/>
			</div>
		{/if}

		<!-- O livro fechado no canto direito, sem fundo, por cima do documento, enquanto o chat
		     está escondido -->
		{#if !aberto}
			<button
				bind:this={botaoLivro}
				type="button"
				onclick={() => (aberto = true)}
				aria-label="Perguntar ao {nomeTutor}"
				title="Perguntar ao {nomeTutor}"
				class="absolute right-4 bottom-4 z-20 rounded-tile transition-transform duration-150 ease-out hover:-translate-y-0.5 focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none motion-reduce:hover:translate-y-0"
			>
				<AvatarLivro tamanho={56} estado={chat.gerando ? 'processando' : 'inativo'} />
			</button>
		{/if}
	</div>
</div>

<!-- Celular: folha de baixo por cima do arquivo -->
<dialog
	bind:this={folha}
	onclose={() => {
		if (!largo.current && aberto) void fechar();
	}}
	onclick={(e) => {
		// Toque no fundo fecha; o Esc e o botão de fechar do chat também
		if (e.target === folha) folha?.close();
	}}
	aria-label="Chat com o {nomeTutor}"
	class="mx-0 mt-auto mb-0 h-[85dvh] max-h-[85dvh] w-full max-w-none overflow-hidden bg-transparent p-2 pb-[max(0.5rem,env(safe-area-inset-bottom))] text-ink backdrop:bg-ink/40 backdrop:backdrop-blur-[2px] open:flex open:flex-col motion-safe:open:animate-[folha-subir_280ms_cubic-bezier(0.32,0.72,0,1)] motion-safe:backdrop:animate-[fundo-entrar_200ms_ease-out]"
>
	{#if folhaAberta}
		<ChatLateral
			{chat}
			{nomeTutor}
			tituloArquivo={arquivo.titulo}
			tutorConhece={arquivo.tutor_conhece}
			{bloqueio}
			{sugestoes}
			onfechar={() => folha?.close()}
		/>
	{/if}
</dialog>
