<script lang="ts">
	import { MediaQuery } from 'svelte/reactivity';
	import type { MensagemChat } from '#hooks/use-chat.svelte.ts';
	import type { Fonte } from '#tipos/index.ts';
	import BolhaAluno from './bolha-aluno.svelte';
	import RespostaTutor from './resposta-tutor.svelte';

	/**
	 * Mensagens de uma conversa. Rola sozinha para o fim enquanto a resposta chega, a não ser
	 * que o aluno tenha subido para ler algo antes. No mobile a lista não tem rolagem própria:
	 * rola a página inteira (docs/design/MOBILE.md, seção 4.2).
	 */
	let {
		mensagens,
		nomeTutor,
		avaliavel = false,
		gerando = false,
		rotuloAutor = 'Você',
		onavaliar,
		ontentarnovamente,
		onabrirfonte,
		podeAbrirFonte,
		rolagemPropria = false
	}: {
		mensagens: MensagemChat[];
		nomeTutor: string;
		avaliavel?: boolean;
		gerando?: boolean;
		rotuloAutor?: string;
		onavaliar?: (mensagemId: number, valor: 1 | -1) => void;
		ontentarnovamente?: (mensagemId: number) => void;
		onabrirfonte?: (fonte: Fonte) => void;
		podeAbrirFonte?: (fonte: Fonte) => boolean;
		/** Rolagem sempre na própria lista, também no mobile (ex.: painel ao lado de um arquivo). */
		rolagemPropria?: boolean;
	} = $props();

	let rolagem = $state<HTMLDivElement>();
	let colado = true;
	let quantidade = 0;
	const mobile = new MediaQuery('max-width: 767.98px');
	const rolaJanela = $derived(mobile.current && !rolagemPropria);

	function aoRolar() {
		if (!rolagem || rolaJanela) return;
		colado = rolagem.scrollHeight - rolagem.scrollTop - rolagem.clientHeight < 80;
	}

	function aoRolarJanela() {
		if (!rolaJanela) return;
		const doc = document.documentElement;
		colado = doc.scrollHeight - window.scrollY - window.innerHeight < 120;
	}

	$effect.pre(() => {
		// Dependências: quantidade e texto da última mensagem
		void mensagens.length;
		const ultima = mensagens[mensagens.length - 1];
		void ultima?.conteudo;
		// Quem acabou de perguntar quer ver a resposta: volta a acompanhar o fim
		if (mensagens.slice(quantidade).some((m) => m.autor === 'aluno')) colado = true;
		quantidade = mensagens.length;
		if (!rolagem || !colado) return;
		queueMicrotask(() => {
			if (rolaJanela) window.scrollTo({ top: document.documentElement.scrollHeight });
			else if (rolagem) rolagem.scrollTop = rolagem.scrollHeight;
		});
	});
</script>

<svelte:window onscroll={aoRolarJanela} />

<div
	bind:this={rolagem}
	onscroll={aoRolar}
	class={[
		'py-2',
		rolagemPropria
			? 'min-h-0 flex-1 overflow-y-auto px-1'
			: 'md:min-h-0 md:flex-1 md:overflow-y-auto md:px-1'
	]}
>
	<ol class="flex flex-col gap-6 md:gap-5" aria-label="Mensagens da conversa">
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
						{podeAbrirFonte}
					/>
				{/if}
			</li>
		{/each}
	</ol>
</div>
