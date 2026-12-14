<script lang="ts">
	import type { MensagemChat } from '#hooks/use-chat.svelte.ts';
	import type { Fonte } from '#tipos/index.ts';
	import BolhaAluno from './bolha-aluno.svelte';
	import RespostaTutor from './resposta-tutor.svelte';

	/**
	 * Mensagens de uma conversa. Rola sozinha para o fim enquanto a resposta chega, a não ser
	 * que o aluno tenha subido para ler algo antes.
	 */
	let {
		mensagens,
		nomeTutor,
		avaliavel = false,
		gerando = false,
		rotuloAutor = 'Você',
		onavaliar,
		ontentarnovamente,
		onabrirfonte
	}: {
		mensagens: MensagemChat[];
		nomeTutor: string;
		avaliavel?: boolean;
		gerando?: boolean;
		rotuloAutor?: string;
		onavaliar?: (mensagemId: number, valor: 1 | -1) => void;
		ontentarnovamente?: (mensagemId: number) => void;
		onabrirfonte?: (fonte: Fonte) => void;
	} = $props();

	let rolagem = $state<HTMLDivElement>();
	let colado = true;

	function aoRolar() {
		if (!rolagem) return;
		colado = rolagem.scrollHeight - rolagem.scrollTop - rolagem.clientHeight < 80;
	}

	$effect.pre(() => {
		// Dependências: quantidade e texto da última mensagem
		void mensagens.length;
		void mensagens[mensagens.length - 1]?.conteudo;
		if (!rolagem || !colado) return;
		queueMicrotask(() => {
			if (rolagem) rolagem.scrollTop = rolagem.scrollHeight;
		});
	});
</script>

<div bind:this={rolagem} onscroll={aoRolar} class="min-h-0 flex-1 overflow-y-auto px-1 py-2">
	<ol class="flex flex-col gap-5" aria-label="Mensagens da conversa">
		{#each mensagens as mensagem (mensagem.chave)}
			<li>
				{#if mensagem.autor === 'aluno'}
					<BolhaAluno
						conteudo={mensagem.conteudo}
						{rotuloAutor}
						podeTentarNovamente={mensagem.pode_tentar_novamente && mensagem.id > 0}
						desabilitado={gerando}
						ontentarnovamente={ontentarnovamente ? () => ontentarnovamente(mensagem.id) : undefined}
					/>
				{:else}
					<RespostaTutor
						conteudo={mensagem.conteudo}
						fontes={mensagem.fontes}
						gerando={mensagem.status === 'gerando'}
						{nomeTutor}
						avaliacao={mensagem.avaliacao}
						avaliavel={avaliavel && mensagem.id > 0}
						onavaliar={onavaliar ? (valor: 1 | -1) => onavaliar(mensagem.id, valor) : undefined}
						{onabrirfonte}
					/>
				{/if}
			</li>
		{/each}
	</ol>
</div>
