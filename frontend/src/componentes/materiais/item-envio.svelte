<script lang="ts">
	import { Badge, BotaoIcone, Icone } from '#componentes/ui/index.ts';
	import { formatarTamanho } from '#lib/materiais.ts';
	import type { EnvioEmAndamento } from '#hooks/use-materiais.svelte.ts';

	/** Linha de um arquivo em envio: barra de progresso do upload ou o erro, com opção de dispensar. */
	let {
		envio,
		ondescartar,
		onusarexistente
	}: {
		envio: EnvioEmAndamento;
		ondescartar: (chave: number) => void;
		/** Arquivo repetido (UC-13): usa o que já está no acervo nesta aba. */
		onusarexistente?: (chave: number) => void;
	} = $props();

	const erro = $derived(envio.etapa === 'erro');
	const duplicado = $derived(erro && !!envio.duplicado && !!onusarexistente);
	const rotulo = $derived(
		{
			preparando: 'Preparando…',
			enviando: `Enviando ${envio.progresso}%`,
			registrando: 'Registrando…',
			erro: 'Falhou'
		}[envio.etapa]
	);
</script>

<!-- Linha de 56px no padrão da LinhaLista; no celular a ação "usar o que já existe" desce para baixo do nome -->
<li class="flex min-h-14 items-center gap-3 py-2">
	<span
		class="grid size-9 shrink-0 place-items-center self-start rounded-tile bg-muted text-ink-2 max-md:mt-0.5 md:self-center"
	>
		<Icone nome="enviar-arquivo" tamanho={18} />
	</span>
	<div class="min-w-0 flex-1">
		<p class="truncate text-sm font-medium text-ink" title={envio.nome}>{envio.nome}</p>
		{#if erro}
			<p class="text-xs text-ink-2">{envio.erro}</p>
		{:else}
			<p class="truncate text-xs text-ink-2 tabular-nums">{formatarTamanho(envio.tamanho)}</p>
		{/if}
		{#if duplicado}
			<div class="mt-2 md:hidden">{@render usarExistente()}</div>
		{/if}
	</div>
	<div class="flex shrink-0 items-center gap-2">
		<Badge variante={erro ? 'danger' : 'primary'}>
			<span class="tabular-nums">{rotulo}</span>
		</Badge>
		{#if duplicado}
			<span class="hidden md:inline-flex">{@render usarExistente()}</span>
		{/if}
		{#if erro}
			<BotaoIcone
				icone="fechar"
				rotulo="Dispensar {envio.nome}"
				class="max-md:size-11"
				onclick={() => ondescartar(envio.chave)}
			/>
		{/if}
	</div>
</li>
{#if !erro}
	<li class="pb-3 pl-12">
		<div
			role="progressbar"
			aria-label="Envio de {envio.nome}"
			aria-valuemin="0"
			aria-valuemax="100"
			aria-valuenow={envio.progresso}
			class="h-1.5 overflow-hidden rounded-full bg-muted"
		>
			<div
				class="h-full rounded-full bg-primary transition-[width] duration-200 ease-out motion-reduce:transition-none"
				style:width="{envio.progresso}%"
			></div>
		</div>
	</li>
{/if}

{#snippet usarExistente()}
	<button
		type="button"
		class="inline-flex h-11 items-center rounded-full border border-ink px-4 text-xs font-semibold whitespace-nowrap text-ink transition-colors duration-150 ease-out hover:bg-muted focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none md:h-8 md:px-3"
		onclick={() => onusarexistente?.(envio.chave)}
	>
		Usar o que já existe
	</button>
{/snippet}
