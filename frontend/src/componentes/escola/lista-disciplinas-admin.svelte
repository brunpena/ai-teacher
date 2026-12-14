<script lang="ts">
	import { Badge, Botao, Card, EstadoVazio, Selecao } from '#componentes/ui/index.ts';
	import type { Disciplina } from '#tipos/index.ts';

	/** Disciplinas da escola para o admin (UC-09): filtro de arquivadas e arquivar/desarquivar. */
	let {
		disciplinas,
		ocupado = null,
		onarquivar,
		ondesarquivar,
		sufixoId = ''
	}: {
		sufixoId?: string;
		disciplinas: Disciplina[];
		ocupado?: string | null;
		onarquivar: (id: string) => void;
		ondesarquivar: (id: string) => void;
	} = $props();

	let situacao = $state('ativas');

	const filtradas = $derived(
		disciplinas.filter(
			(d) => situacao === 'todas' || (situacao === 'arquivadas' ? d.arquivada : !d.arquivada)
		)
	);
</script>

<div class="flex flex-col gap-4">
	<Selecao
		id="filtro-disciplinas{sufixoId}"
		rotulo="Situação"
		bind:value={situacao}
		class="sm:max-w-xs"
	>
		<option value="ativas">Ativas</option>
		<option value="arquivadas">Arquivadas</option>
		<option value="todas">Todas</option>
	</Selecao>

	{#if filtradas.length === 0}
		<EstadoVazio
			titulo="Nenhuma disciplina"
			descricao="Crie a primeira disciplina da escola ou ajuste o filtro."
		/>
	{:else}
		<Card semPadding>
			<ul class="divide-y divide-line px-5 py-2 sm:px-6">
				{#each filtradas as d (d.id)}
					<li
						class="flex flex-col gap-3 py-4 sm:flex-row sm:items-center sm:justify-between sm:gap-4"
					>
						<a
							href="/escola/disciplinas/{d.id}"
							class="min-w-0 rounded-tile focus-visible:ring-2 focus-visible:ring-primary focus-visible:outline-none"
						>
							<span class="block truncate text-sm font-medium text-ink hover:underline">
								{d.nome}
							</span>
							<span class="block truncate text-xs text-ink-2">
								{[d.codigo, d.periodo].filter(Boolean).join(' · ') || 'Sem código ou período'}
							</span>
						</a>
						<div class="flex flex-wrap items-center gap-2 sm:shrink-0">
							<Badge variante={d.arquivada ? 'neutra' : 'accent'}>
								{d.arquivada ? 'Arquivada' : 'Ativa'}
							</Badge>
							<Botao href="/escola/disciplinas/{d.id}" variante="ghost" class="h-9 px-4">
								Abrir
							</Botao>
							{#if d.arquivada}
								<Botao
									variante="secundario"
									class="h-9 px-4"
									carregando={ocupado === d.id}
									onclick={() => ondesarquivar(d.id)}
								>
									Desarquivar
								</Botao>
							{:else}
								<Botao
									variante="secundario"
									class="h-9 px-4"
									carregando={ocupado === d.id}
									onclick={() => onarquivar(d.id)}
								>
									Arquivar
								</Botao>
							{/if}
						</div>
					</li>
				{/each}
			</ul>
		</Card>
	{/if}
</div>
