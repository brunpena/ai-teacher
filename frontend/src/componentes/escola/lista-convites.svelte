<script lang="ts">
	import { Badge, Botao, Card, EstadoVazio, Selecao } from '#componentes/ui/index.ts';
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

<div class="flex flex-col gap-4">
	<Selecao id="filtro-status{sufixoId}" rotulo="Status" bind:value={status} class="sm:max-w-xs">
		<option value="">Todos</option>
		<option value="pendente">Pendentes</option>
		<option value="aceito">Aceitos</option>
		<option value="expirado">Expirados</option>
	</Selecao>

	{#if filtrados.length === 0}
		<EstadoVazio titulo="Nenhum convite" descricao="Os convites enviados aparecem aqui." />
	{:else}
		<Card semPadding>
			<ul class="divide-y divide-line px-5 py-2 sm:px-6">
				{#each filtrados as c (c.id)}
					<li
						class="flex flex-col gap-3 py-4 sm:flex-row sm:items-center sm:justify-between sm:gap-4"
					>
						<div class="min-w-0">
							<p class="truncate text-sm font-medium text-ink">{c.email}</p>
							<p class="text-xs text-ink-2 tabular-nums">
								Enviado em {formatarData(c.criado_em)}
								{#if c.status === 'aceito' && c.aceito_em}
									· aceito em {formatarData(c.aceito_em)}
								{:else}
									· {c.status === 'expirado' ? 'expirou' : 'expira'} em {formatarData(c.expira_em)}
								{/if}
							</p>
						</div>
						<div class="flex flex-wrap items-center gap-2 sm:shrink-0">
							<Badge>{ROTULO_PAPEL[c.papel] ?? c.papel}</Badge>
							<Badge variante={variantes[c.status]}>{ROTULO_STATUS_CONVITE[c.status]}</Badge>
							{#if c.status !== 'aceito'}
								<Botao
									variante="secundario"
									class="h-9 px-4"
									carregando={reenviando === c.id}
									onclick={() => onreenviar(c.id)}
								>
									Reenviar
								</Botao>
							{/if}
						</div>
					</li>
				{/each}
			</ul>
		</Card>
	{/if}
</div>
