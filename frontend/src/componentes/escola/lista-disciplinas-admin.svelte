<script lang="ts">
	import { Badge, Botao, Card, EstadoVazio, Icone, Selecao } from '#componentes/ui/index.ts';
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

<div class="flex flex-col gap-3 md:gap-4">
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
			descricao={disciplinas.length === 0
				? 'Crie a primeira disciplina da escola em “Nova disciplina”.'
				: 'Nenhuma disciplina nesta situação. Troque o filtro para ver as outras.'}
		/>
	{:else}
		<Card semPadding>
			<p class="px-4 pt-4 text-xs text-ink-2 tabular-nums sm:px-6" aria-live="polite">
				{filtradas.length}
				{filtradas.length === 1 ? 'disciplina' : 'disciplinas'}
			</p>
			<ul class="divide-y divide-line px-4 pb-2 sm:px-6">
				{#each filtradas as d (d.id)}
					<li
						class="flex flex-col gap-2 py-3 sm:flex-row sm:items-center sm:justify-between sm:gap-4"
					>
						<!-- A área do nome é o link para o detalhe: alvo de toque com no mínimo 44px. -->
						<a
							href="/escola/disciplinas/{d.id}"
							class="group flex min-h-11 min-w-0 flex-1 items-center gap-3 rounded-tile focus-visible:ring-2 focus-visible:ring-primary focus-visible:outline-none"
						>
							<span class="min-w-0 flex-1">
								<span class="block truncate text-sm font-medium text-ink group-hover:underline">
									{d.nome}
								</span>
								<span class="block truncate text-xs text-ink-2">
									{[d.codigo, d.periodo].filter(Boolean).join(' · ') || 'Sem código ou período'}
								</span>
							</span>
							<Icone nome="seta-direita" tamanho={18} class="shrink-0 text-ink-3 sm:hidden" />
						</a>
						<div class="flex items-center justify-between gap-2 sm:shrink-0 sm:justify-end">
							<Badge variante={d.arquivada ? 'neutra' : 'accent'}>
								{d.arquivada ? 'Arquivada' : 'Ativa'}
							</Badge>
							<div class="flex items-center gap-2">
								<Botao
									href="/escola/disciplinas/{d.id}"
									variante="ghost"
									class="h-9 px-4 max-sm:hidden"
								>
									Abrir
								</Botao>
								<Botao
									variante="secundario"
									class="h-11 px-4 sm:h-9"
									aria-label="{d.arquivada ? 'Desarquivar' : 'Arquivar'} {d.nome}"
									carregando={ocupado === d.id}
									disabled={ocupado !== null && ocupado !== d.id}
									onclick={() => (d.arquivada ? ondesarquivar(d.id) : onarquivar(d.id))}
								>
									{d.arquivada ? 'Desarquivar' : 'Arquivar'}
								</Botao>
							</div>
						</div>
					</li>
				{/each}
			</ul>
		</Card>
	{/if}
</div>
