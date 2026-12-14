<script lang="ts">
	import Botao from '#componentes/ui/botao.svelte';
	import Carregando from '#componentes/ui/carregando.svelte';
	import Icone from '#componentes/ui/icone.svelte';
	import type { Conversa } from '#tipos/index.ts';

	/**
	 * Conversas anteriores (UC-21, RF-34), mais recentes primeiro, e o botão de nova conversa.
	 * Usada na coluna lateral (desktop) e na gaveta (mobile) do chat.
	 */
	let {
		conversas,
		atualId,
		carregando = false,
		onselecionar,
		onnova
	}: {
		conversas: Conversa[];
		atualId: string | null;
		carregando?: boolean;
		onselecionar: (id: string) => void;
		onnova: () => void;
	} = $props();

	const formatoData = new Intl.DateTimeFormat('pt-BR', {
		day: '2-digit',
		month: 'short',
		hour: '2-digit',
		minute: '2-digit'
	});

	const foco =
		'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none';
</script>

<div class="flex min-h-0 flex-1 flex-col gap-3">
	<Botao variante="secundario" onclick={onnova} class="h-11">
		<Icone nome="mais" tamanho={18} />
		Nova conversa
	</Botao>

	<p class="px-1 text-xs font-medium tracking-wide text-ink-2 uppercase">Conversas anteriores</p>

	{#if carregando && !conversas.length}
		<Carregando tipo="skeleton" linhas={4} rotulo="Carregando conversas…" />
	{:else if !conversas.length}
		<p class="px-1 text-sm text-ink-2">Nenhuma conversa ainda. Faça a primeira pergunta.</p>
	{:else}
		<ul class="-mx-1 flex min-h-0 flex-col gap-1 overflow-y-auto px-1 py-1">
			{#each conversas as conversa (conversa.id)}
				{@const ativa = conversa.id === atualId}
				<li>
					<button
						type="button"
						aria-current={ativa ? 'true' : undefined}
						onclick={() => onselecionar(conversa.id)}
						class={[
							'flex w-full flex-col items-start gap-0.5 rounded-tile px-3 py-2.5 text-left transition-colors duration-150 ease-out',
							ativa ? 'bg-primary-soft' : 'hover:bg-muted',
							foco
						]}
					>
						<span
							class={[
								'line-clamp-2 text-sm font-medium',
								ativa ? 'text-primary-soft-ink' : 'text-ink'
							]}
						>
							{conversa.titulo ?? 'Nova conversa'}
						</span>
						<span class="text-xs text-ink-2">
							{formatoData.format(new Date(conversa.atualizado_em))}
						</span>
					</button>
				</li>
			{/each}
		</ul>
	{/if}
</div>
