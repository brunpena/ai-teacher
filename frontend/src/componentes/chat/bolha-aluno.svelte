<script lang="ts">
	import Icone from '#componentes/ui/icone.svelte';

	/**
	 * Pergunta do aluno (DESIGN.md, seção 7): bolha `strong` com texto `strong-ink` e avatar.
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
	<div class="flex max-w-[min(100%,40rem)] items-start gap-2.5">
		<span
			aria-hidden="true"
			class="mt-0.5 grid size-8 shrink-0 place-items-center rounded-full bg-muted text-ink-2"
		>
			<Icone nome="usuario" tamanho={16} />
		</span>
		<p
			class="min-w-0 rounded-[18px] rounded-tl-md bg-strong px-4 py-2.5 text-sm leading-relaxed break-words whitespace-pre-wrap text-strong-ink"
		>
			{conteudo}
		</p>
	</div>
	{#if podeTentarNovamente && ontentarnovamente}
		<button
			type="button"
			disabled={desabilitado}
			onclick={ontentarnovamente}
			class="inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-medium text-ink-2 transition-colors duration-150 ease-out hover:bg-muted hover:text-ink focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-60"
		>
			<Icone nome="recarregar" tamanho={14} />
			Sem resposta. Tentar de novo
		</button>
	{/if}
</article>
