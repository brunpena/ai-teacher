<script lang="ts">
	import Icone from '#componentes/ui/icone.svelte';

	/**
	 * Pergunta do aluno (DESIGN.md, seção 7): bolha `strong` com texto `strong-ink` e avatar.
	 * No mobile some o avatar e a bolha vai até 85% da largura (MOBILE.md, seção 4.2).
	 * Quando ficou sem resposta (falha do provedor ou cancelada), mostra "Tentar de novo" (UC-18).
	 */
	let {
		conteudo,
		rotuloAutor = 'Você',
		podeTentarNovamente = false,
		desabilitado = false,
		ontentarnovamente
	}: {
		conteudo: string;
		rotuloAutor?: string;
		podeTentarNovamente?: boolean;
		desabilitado?: boolean;
		ontentarnovamente?: () => void;
	} = $props();
</script>

<article class="flex flex-col items-end gap-2" aria-label="Mensagem de {rotuloAutor}">
	<div class="flex max-w-[85%] items-start gap-2.5 md:max-w-[min(100%,40rem)]">
		<span
			aria-hidden="true"
			class="mt-0.5 hidden size-8 shrink-0 md:grid place-items-center rounded-full bg-muted text-ink-2"
		>
			<Icone nome="usuario" tamanho={16} />
		</span>
		<p
			class="min-w-0 rounded-[22px] rounded-br-md bg-strong px-4 py-2.5 text-[15px] md:rounded-[18px] md:rounded-tl-md md:rounded-br-[18px] md:text-sm leading-relaxed break-words whitespace-pre-wrap text-strong-ink"
		>
			{conteudo}
		</p>
	</div>
	{#if podeTentarNovamente && ontentarnovamente}
		<button
			type="button"
			disabled={desabilitado}
			onclick={ontentarnovamente}
			class="inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs max-md:min-h-11 font-medium text-ink-2 transition-colors duration-150 ease-out hover:bg-muted hover:text-ink focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-60"
		>
			<Icone nome="recarregar" tamanho={14} />
			Sem resposta. Tentar de novo
		</button>
	{/if}
</article>
