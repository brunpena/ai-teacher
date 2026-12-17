<script lang="ts">
	import type { Snippet } from 'svelte';
	import { MediaQuery } from 'svelte/reactivity';
	import type { Chat } from '#hooks/use-chat.svelte.ts';
	import Badge from '#componentes/ui/badge.svelte';
	import Carregando from '#componentes/ui/carregando.svelte';
	import BotaoIcone from '#componentes/ui/botao-icone.svelte';
	import Gaveta from '#componentes/ui/gaveta.svelte';
	import MotivoMarca from '#componentes/ui/motivo-marca.svelte';
	import { storeNavegacaoMobile as nav } from '#store/store-navegacao-mobile.svelte.ts';
	import type { Fonte } from '#tipos/index.ts';
	import AvatarLivro from './avatar-livro.svelte';
	import { carregarRenderizador } from './conteudo-markdown.svelte';
	import ListaConversas from './lista-conversas.svelte';
	import ListaMensagens from './lista-mensagens.svelte';
	import RodapeChat from './rodape-chat.svelte';

	/**
	 * Tela de conversa com o tutor (UC-18 a UC-21), usada pelo aluno e pela área de teste do
	 * professor (UC-15). Recebe o hook `useChat` já criado pela página.
	 * - `bloqueio`: motivo para não enviar perguntas (disciplina arquivada, tutor não liberado).
	 * - `topo`: conteúdo extra acima das mensagens (ex.: o aviso da área de teste).
	 *
	 * No mobile (docs/design/MOBILE.md, seção 4) a conversa ocupa a tela inteira, sem card: as
	 * mensagens rolam com a página, a caixa de mensagem fica presa embaixo, as conversas vão
	 * para a gaveta de navegação e "nova conversa" vai para a barra superior.
	 */
	let {
		chat,
		nomeTutor,
		bloqueio = null,
		rotuloAutor = 'Você',
		onabrirfonte,
		podeAbrirFonte,
		topo
	}: {
		chat: Chat;
		nomeTutor: string;
		bloqueio?: string | null;
		rotuloAutor?: string;
		onabrirfonte?: (fonte: Fonte) => void;
		podeAbrirFonte?: (fonte: Fonte) => boolean;
		topo?: Snippet;
	} = $props();

	let gavetaAberta = $state(false);
	let rodape = $state<{ focar: () => void }>();
	let alturaRodape = $state(0);
	const mobile = new MediaQuery('max-width: 767.98px');
	// A gaveta de conversas só existe entre `md` e `lg` (abaixo é a gaveta de navegação, acima a coluna)
	const tabletMedio = new MediaQuery('(min-width: 768px) and (max-width: 1023.98px)');

	$effect(() => {
		if (!tabletMedio.current) gavetaAberta = false;
	});

	// Empresta as conversas à gaveta e o "nova conversa" à barra do mobile
	$effect(() => nav.registrar({ secao: lista, acao: botaoNova }));

	// Baixa o markdown com o navegador ocioso: a primeira resposta já chega formatada
	$effect(() => {
		// O Safari do iOS não tem requestIdleCallback: lá vai por um setTimeout curto
		if (!('requestIdleCallback' in window)) {
			const id = setTimeout(() => void carregarRenderizador(), 1500);
			return () => clearTimeout(id);
		}
		const id = requestIdleCallback(() => void carregarRenderizador(), { timeout: 2000 });
		return () => cancelIdleCallback(id);
	});

	const conversaAtual = $derived(chat.conversas.find((c) => c.id === chat.conversaAtualId) ?? null);

	function selecionar(id: string) {
		gavetaAberta = false;
		nav.fechar();
		if (id !== chat.conversaAtualId) void chat.abrirConversa(id);
	}

	function nova() {
		gavetaAberta = false;
		nav.fechar();
		chat.novaConversa();
		rodape?.focar();
	}
</script>

{#snippet lista()}
	<ListaConversas
		conversas={chat.conversas}
		atualId={chat.conversaAtualId}
		carregando={chat.carregandoConversas}
		onselecionar={selecionar}
		onnova={nova}
	/>
{/snippet}

{#snippet botaoNova()}
	<BotaoIcone
		icone="mais"
		rotulo="Nova conversa"
		class="size-11 text-ink shadow-card"
		onclick={nova}
	/>
{/snippet}

<div
	class="flex flex-col md:h-[calc(100dvh-15rem)] md:min-h-[30rem] md:flex-row md:gap-4"
	style:padding-bottom={mobile.current && alturaRodape ? `${alturaRodape}px` : undefined}
>
	<aside
		aria-label="Conversas"
		class="hidden w-72 shrink-0 flex-col rounded-card border border-line bg-card p-4 shadow-card lg:flex"
	>
		{@render lista()}
	</aside>

	<section
		aria-label="Conversa com {nomeTutor}"
		class="flex min-w-0 flex-1 flex-col gap-3 md:rounded-card md:border md:border-line md:bg-card md:p-5 md:shadow-card"
	>
		<header class="flex items-center gap-3">
			<span class="hidden md:inline-flex lg:hidden">
				<BotaoIcone icone="menu" rotulo="Ver conversas" onclick={() => (gavetaAberta = true)} />
			</span>
			<div class="min-w-0 flex-1">
				<h2 class="truncate text-[15px] font-semibold text-ink">
					{conversaAtual?.titulo ?? 'Nova conversa'}
				</h2>
				<p class="truncate text-xs text-ink-2">{nomeTutor}</p>
			</div>
			{#if chat.restantes !== null}
				<Badge variante={chat.restantes > 0 ? 'neutra' : 'danger'}>
					<span class="tabular-nums">{chat.restantes}</span>
					{chat.restantes === 1 ? 'mensagem restante hoje' : 'mensagens restantes hoje'}
				</Badge>
			{/if}
		</header>

		{#if topo}{@render topo()}{/if}

		{#if chat.carregandoMensagens}
			<Carregando tipo="skeleton" linhas={4} rotulo="Carregando mensagens…" class="flex-1 p-2" />
		{:else if !chat.mensagens.length}
			<div
				class="relative flex flex-1 flex-col items-center justify-center overflow-hidden p-6 text-center max-md:min-h-[calc(100dvh-18rem)]"
			>
				<MotivoMarca />
				<AvatarLivro tamanho={64} />
				<p
					class="mt-4 font-display text-xl font-bold tracking-[-0.01em] text-ink max-md:text-[28px] max-md:tracking-[-0.02em]"
				>
					Pergunte ao {nomeTutor}
				</p>
				<p class="mt-1 max-w-sm text-sm text-ink-2 max-md:text-[15px]">
					As respostas usam só o material desta disciplina e mostram de onde cada informação saiu.
				</p>
			</div>
		{:else}
			<ListaMensagens
				mensagens={chat.mensagens}
				{nomeTutor}
				{rotuloAutor}
				avaliavel={!chat.teste && !bloqueio}
				gerando={chat.gerando}
				onavaliar={chat.teste
					? undefined
					: (id: number, valor: 1 | -1) => void chat.avaliar(id, valor)}
				ontentarnovamente={bloqueio ? undefined : (id: number) => void chat.tentarNovamente(id)}
				{onabrirfonte}
				{podeAbrirFonte}
			/>
		{/if}

		<!-- No mobile fica preso embaixo, na mesma coluna do conteúdo; a altura vira folga da lista -->
		<div
			bind:clientHeight={alturaRodape}
			class="max-md:fixed max-md:inset-x-0 max-md:bottom-0 max-md:z-30 max-md:bg-canvas/90 max-md:px-4 max-md:pt-2 max-md:pb-[calc(env(safe-area-inset-bottom)+0.75rem)] max-md:backdrop-blur-md"
		>
			<RodapeChat bind:this={rodape} {chat} {bloqueio} class="mx-auto w-full max-w-[680px]" />
		</div>
	</section>
</div>

<Gaveta bind:aberta={gavetaAberta} titulo="Conversas">
	{@render lista()}
</Gaveta>
