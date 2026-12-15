<script lang="ts">
	import type { Chat } from '#hooks/use-chat.svelte.ts';
	import Aviso from '#componentes/ui/aviso.svelte';
	import BotaoIcone from '#componentes/ui/botao-icone.svelte';
	import Carregando from '#componentes/ui/carregando.svelte';
	import AvatarAivo from './avatar-aivo.svelte';
	import CaixaMensagem from './caixa-mensagem.svelte';
	import ListaMensagens from './lista-mensagens.svelte';

	/**
	 * O aivo no canto, ao lado de uma lista ou material aberto (UC-27). Usa o mesmo hook do
	 * chat (`useChat` com `materialId`): a conversa fica ligada ao arquivo e o tutor sabe qual
	 * é. Sem lista de conversas: abre a mais recente daquele arquivo e "Nova conversa" começa outra.
	 * - `tutorConhece`: o tutor leu o arquivo (está ligado a ele e pronto).
	 * - `sugestoes`: perguntas prontas no estado vazio.
	 */
	let {
		chat,
		nomeTutor,
		tituloArquivo,
		tutorConhece,
		bloqueio = null,
		sugestoes = [],
		onfechar
	}: {
		chat: Chat;
		nomeTutor: string;
		tituloArquivo: string;
		tutorConhece: boolean;
		bloqueio?: string | null;
		sugestoes?: string[];
		onfechar?: () => void;
	} = $props();

	let texto = $state('');
	let caixa = $state<{ focar: () => void }>();
	const motivo = $derived(bloqueio ?? (chat.limite ? 'Limite diário atingido.' : null));

	async function enviar(valor: string) {
		texto = '';
		const aceita = await chat.enviar(valor);
		if (!aceita && !texto) texto = valor;
		caixa?.focar();
	}

	function nova() {
		chat.novaConversa();
		caixa?.focar();
	}
</script>

<section
	aria-label="Conversa com {nomeTutor} sobre {tituloArquivo}"
	class="flex h-full min-h-0 flex-col gap-3 rounded-card border border-line bg-card p-4 shadow-card"
>
	<header class="flex items-center gap-3">
		<AvatarAivo pensando={chat.gerando} />
		<div class="min-w-0 flex-1">
			<h2 class="truncate font-display text-[15px] font-bold text-ink">{nomeTutor}</h2>
			<p class="truncate text-xs text-ink-2">
				{tutorConhece ? `Lendo "${tituloArquivo}" com você` : 'Ajuda com o material da disciplina'}
			</p>
		</div>
		<BotaoIcone icone="mais" rotulo="Nova conversa" onclick={nova} disabled={chat.gerando} />
		{#if onfechar}
			<BotaoIcone icone="fechar" rotulo="Esconder o {nomeTutor}" onclick={onfechar} />
		{/if}
	</header>

	{#if !tutorConhece && !bloqueio}
		<Aviso tipo="info">
			O professor não ligou este arquivo ao tutor: ele responde com o resto do material da
			disciplina e não conhece as questões daqui. Cole o enunciado na pergunta.
		</Aviso>
	{/if}

	{#if chat.carregandoMensagens || chat.carregandoConversas}
		<Carregando tipo="skeleton" linhas={3} rotulo="Carregando a conversa…" class="flex-1 p-2" />
	{:else if !chat.mensagens.length}
		<div class="flex flex-1 flex-col justify-end gap-3 overflow-y-auto pb-1">
			<p class="text-sm text-ink-2">
				Travou em alguma questão? Pergunte aqui. Eu explico o caminho sem entregar a resposta
				pronta, a não ser que o professor permita.
			</p>
			{#if sugestoes.length && !motivo}
				<ul class="flex flex-col gap-2" aria-label="Sugestões de pergunta">
					{#each sugestoes as sugestao (sugestao)}
						<li>
							<button
								type="button"
								class="w-full rounded-tile border border-line bg-lavender-soft px-3 py-2 text-left text-sm text-ink transition-colors duration-150 ease-out hover:border-primary focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none"
								onclick={() => void enviar(sugestao)}
							>
								{sugestao}
							</button>
						</li>
					{/each}
				</ul>
			{/if}
		</div>
	{:else}
		<ListaMensagens
			mensagens={chat.mensagens}
			{nomeTutor}
			avaliavel={!bloqueio}
			gerando={chat.gerando}
			rolagemPropria
			onavaliar={(id: number, valor: 1 | -1) => void chat.avaliar(id, valor)}
			ontentarnovamente={bloqueio ? undefined : (id: number) => void chat.tentarNovamente(id)}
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
		placeholder="Pergunte sobre este arquivo…"
		onenviar={enviar}
		oncancelar={chat.cancelar}
	/>
</section>
