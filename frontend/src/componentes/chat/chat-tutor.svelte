<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { Chat } from '#hooks/use-chat.svelte.ts';
	import Aviso from '#componentes/ui/aviso.svelte';
	import Badge from '#componentes/ui/badge.svelte';
	import BotaoIcone from '#componentes/ui/botao-icone.svelte';
	import Carregando from '#componentes/ui/carregando.svelte';
	import type { Fonte } from '#tipos/index.ts';
	import CaixaMensagem from './caixa-mensagem.svelte';
	import GavetaConversas from './gaveta-conversas.svelte';
	import ListaConversas from './lista-conversas.svelte';
	import ListaMensagens from './lista-mensagens.svelte';

	/**
	 * Tela de conversa com o tutor (UC-18 a UC-21), usada pelo aluno e pela área de teste do
	 * professor (UC-15). Recebe o hook `useChat` já criado pela página.
	 * - `bloqueio`: motivo para não enviar perguntas (disciplina arquivada, tutor não liberado).
	 * - `topo`: conteúdo extra acima das mensagens (ex.: o aviso da área de teste).
	 */
	let {
		chat,
		nomeTutor,
		bloqueio = null,
		rotuloAutor = 'Você',
		onabrirfonte,
		topo
	}: {
		chat: Chat;
		nomeTutor: string;
		bloqueio?: string | null;
		rotuloAutor?: string;
		onabrirfonte?: (fonte: Fonte) => void;
		topo?: Snippet;
	} = $props();

	let texto = $state('');
	let gavetaAberta = $state(false);
	let caixa = $state<{ focar: () => void }>();

	const conversaAtual = $derived(chat.conversas.find((c) => c.id === chat.conversaAtualId) ?? null);
	const motivo = $derived(bloqueio ?? (chat.limite ? 'Limite diário atingido.' : null));

	async function enviar(valor: string) {
		texto = '';
		const aceita = await chat.enviar(valor);
		// Recusada antes de ser salva: o texto volta para a caixa
		if (!aceita && !texto) texto = valor;
		caixa?.focar();
	}

	function selecionar(id: string) {
		gavetaAberta = false;
		if (id !== chat.conversaAtualId) void chat.abrirConversa(id);
	}

	function nova() {
		gavetaAberta = false;
		chat.novaConversa();
		caixa?.focar();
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

<div class="flex h-[calc(100dvh-15rem)] min-h-[30rem] gap-4 max-md:h-[calc(100dvh-17rem)]">
	<aside
		aria-label="Conversas"
		class="hidden w-72 shrink-0 flex-col rounded-card border border-line bg-card p-4 shadow-card lg:flex"
	>
		{@render lista()}
	</aside>

	<section
		aria-label="Conversa com {nomeTutor}"
		class="flex min-w-0 flex-1 flex-col gap-3 rounded-card border border-line bg-card p-3 shadow-card sm:p-5"
	>
		<header class="flex items-center gap-3">
			<BotaoIcone
				icone="menu"
				rotulo="Ver conversas"
				class="lg:hidden"
				onclick={() => (gavetaAberta = true)}
			/>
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
				class="relative flex flex-1 flex-col items-center justify-center overflow-hidden p-6 text-center"
			>
				<span aria-hidden="true" class="absolute top-6 left-8 text-3xl text-chart-3 opacity-40">
					✦
				</span>
				<span
					aria-hidden="true"
					class="absolute right-10 bottom-8 text-5xl text-chart-3 opacity-30"
				>
					✦
				</span>
				<span
					aria-hidden="true"
					class="grid size-12 place-items-center rounded-tile bg-primary-soft text-xl text-primary-soft-ink"
				>
					✦
				</span>
				<p class="mt-4 font-display text-xl font-bold tracking-[-0.01em] text-ink">
					Pergunte ao {nomeTutor}
				</p>
				<p class="mt-1 max-w-sm text-sm text-ink-2">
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
			/>
		{/if}

		<p class="sr-only" aria-live="polite">{chat.anunciado}</p>

		{#if chat.limite}
			<Aviso tipo="info">{chat.limite.mensagem}</Aviso>
		{:else if chat.erro}
			<Aviso>{chat.erro}</Aviso>
		{/if}

		<CaixaMensagem
			bind:this={caixa}
			bind:valor={texto}
			gerando={chat.gerando}
			desabilitado={!!motivo}
			motivoDesabilitado={motivo}
			onenviar={enviar}
			oncancelar={chat.cancelar}
		/>
	</section>
</div>

<GavetaConversas bind:aberta={gavetaAberta}>
	{@render lista()}
</GavetaConversas>
