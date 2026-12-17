<script lang="ts">
	import { Badge, Botao, Icone, ListaFiltrada, Selecao } from '#componentes/ui/index.ts';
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

<ListaFiltrada
	itens={filtradas}
	chave={(d: Disciplina) => d.id}
	singular="disciplina"
	plural="disciplinas"
	classeLinha="gap-2 py-3"
	vazioTitulo="Nenhuma disciplina"
	vazioDescricao={disciplinas.length === 0
		? 'Crie a primeira disciplina da escola em “Nova disciplina”.'
		: 'Nenhuma disciplina nesta situação. Troque o filtro para ver as outras.'}
>
	{#snippet filtros()}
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
	{/snippet}

	{#snippet linha(d: Disciplina)}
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
				<Botao href="/escola/disciplinas/{d.id}" variante="ghost" class="h-9 px-4 max-sm:hidden">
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
	{/snippet}
</ListaFiltrada>
