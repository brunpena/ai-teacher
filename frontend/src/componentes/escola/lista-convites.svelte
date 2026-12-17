<script lang="ts">
	import { Badge, Botao, ListaFiltrada, Selecao } from '#componentes/ui/index.ts';
	import { ROTULO_PAPEL, ROTULO_STATUS_CONVITE, formatarData } from '#lib/formatadores.ts';
	import type { ConviteNaLista, StatusConvite } from '#tipos/index.ts';

	/** Convites da escola com status (pendente, aceito, expirado) e reenvio (UC-08, RF-12). */
	let {
		convites,
		reenviando = null,
		onreenviar,
		sufixoId = ''
	}: {
		sufixoId?: string;
		convites: ConviteNaLista[];
		reenviando?: string | null;
		onreenviar: (id: string) => void;
	} = $props();

	let status = $state('');

	const filtrados = $derived(convites.filter((c) => !status || c.status === status));
	const variantes: Record<StatusConvite, 'accent' | 'primary' | 'neutra'> = {
		pendente: 'primary',
		aceito: 'accent',
		expirado: 'neutra'
	};
</script>

<ListaFiltrada
	itens={filtrados}
	chave={(c: ConviteNaLista) => c.id}
	singular="convite"
	plural="convites"
	vazioTitulo="Nenhum convite"
	vazioDescricao={status
		? 'Nenhum convite com este status. Troque o filtro para ver os outros.'
		: 'Os convites enviados aparecem aqui.'}
>
	{#snippet filtros()}
		<Selecao id="filtro-status{sufixoId}" rotulo="Status" bind:value={status} class="sm:max-w-xs">
			<option value="">Todos</option>
			<option value="pendente">Pendentes</option>
			<option value="aceito">Aceitos</option>
			<option value="expirado">Expirados</option>
		</Selecao>
	{/snippet}

	{#snippet linha(c: ConviteNaLista)}
		<div class="min-w-0">
			<p class="text-sm font-medium wrap-anywhere text-ink sm:truncate">{c.email}</p>
			<p class="text-xs text-ink-2 tabular-nums">
				Enviado em {formatarData(c.criado_em)}
				{#if c.status === 'aceito' && c.aceito_em}
					· aceito em {formatarData(c.aceito_em)}
				{:else}
					· {c.status === 'expirado' ? 'expirou' : 'expira'} em {formatarData(c.expira_em)}
				{/if}
			</p>
		</div>
		<div class="flex items-center justify-between gap-2 sm:shrink-0 sm:justify-end">
			<div class="flex flex-wrap items-center gap-2">
				<Badge>{ROTULO_PAPEL[c.papel] ?? c.papel}</Badge>
				<Badge variante={variantes[c.status]}>{ROTULO_STATUS_CONVITE[c.status]}</Badge>
			</div>
			{#if c.status !== 'aceito'}
				<Botao
					variante="secundario"
					class="h-11 shrink-0 px-4 sm:h-9"
					aria-label="Reenviar convite para {c.email}"
					carregando={reenviando === c.id}
					disabled={reenviando !== null && reenviando !== c.id}
					onclick={() => onreenviar(c.id)}
				>
					Reenviar
				</Botao>
			{/if}
		</div>
	{/snippet}
</ListaFiltrada>
