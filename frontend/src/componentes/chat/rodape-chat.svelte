<script lang="ts">
	import { motivoBloqueio, type Chat } from '#hooks/use-chat.svelte.ts';
	import Aviso from '#componentes/ui/aviso.svelte';
	import { cn } from '#lib/classes.ts';
	import CaixaMensagem from './caixa-mensagem.svelte';

	/**
	 * Parte de baixo de toda conversa com o tutor: o anúncio para leitor de tela, o aviso de
	 * limite ou de erro e a caixa de mensagem. Usada pelo chat da disciplina e pelo do arquivo.
	 * `enviar` e `focar` ficam expostos para quem usa (ex.: as sugestões de pergunta).
	 */
	let {
		chat,
		bloqueio = null,
		placeholder,
		class: classe = ''
	}: {
		chat: Chat;
		bloqueio?: string | null;
		placeholder?: string;
		class?: string;
	} = $props();

	let texto = $state('');
	let caixa = $state<{ focar: () => void }>();
	const motivo = $derived(motivoBloqueio(chat, bloqueio));

	export async function enviar(valor: string) {
		texto = '';
		const aceita = await chat.enviar(valor);
		// Recusada antes de ser salva: o texto volta para a caixa
		if (!aceita && !texto) texto = valor;
		caixa?.focar();
	}

	export function focar() {
		caixa?.focar();
	}
</script>

<div class={cn('flex flex-col gap-3', classe)}>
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
		{placeholder}
		onenviar={enviar}
		oncancelar={chat.cancelar}
	/>
</div>
