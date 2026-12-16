<script lang="ts">
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import BarChartCard from '#componentes/dashboard/bar-chart-card.svelte';
	import DonutCard from '#componentes/dashboard/donut-card.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { LinhaLista, ListCard, StatCard } from '#componentes/ui/index.ts';
	import { formatarDiaMes, formatarDiaMesDoDia, formatarNumero } from '#lib/formatadores.ts';
	import { PERIODOS_PAINEL_DIAS } from '#lib/painel.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
	const painel = $derived(data.painel);

	const barras = $derived(
		painel.perguntas_por_dia.map((d) => ({
			rotulo: formatarDiaMesDoDia(d.data),
			detalhe: `${formatarDiaMesDoDia(d.data)}/${d.data.slice(0, 4)}`,
			valor: d.perguntas
		}))
	);
	const fatias = $derived(painel.assuntos.map((a) => ({ rotulo: a.assunto, valor: a.perguntas })));
	const avaliacoes = $derived(painel.avaliacoes_positivas + painel.avaliacoes_negativas);
</script>

<div class="flex flex-col gap-4 md:gap-6">
	<PageHeader
		titulo={data.disciplina.nome}
		subtitulo="Perguntas e dúvidas da turma nos últimos {painel.dias} dias, sem identificar alunos."
	>
		{#snippet acoes()}
			<nav aria-label="Período do painel" class="flex rounded-full bg-muted p-1">
				{#each PERIODOS_PAINEL_DIAS as dias (dias)}
					<a
						href="{resolve('/(professor)/disciplinas/[id]/painel', {
							id: page.params.id ?? ''
						})}?dias={dias}"
						aria-current={painel.dias === dias ? 'page' : undefined}
						class={[
							'inline-flex h-11 items-center rounded-full px-4 text-sm font-medium whitespace-nowrap tabular-nums transition-colors duration-150 ease-out md:h-8 md:px-3.5 md:text-xs',
							'focus-visible:ring-2 focus-visible:ring-primary focus-visible:outline-none',
							painel.dias === dias ? 'bg-strong text-strong-ink' : 'text-ink-2 hover:text-ink'
						]}
					>
						{dias} dias
					</a>
				{/each}
			</nav>
		{/snippet}
	</PageHeader>

	<div class="grid gap-3 min-[360px]:grid-cols-2 md:gap-4 xl:grid-cols-4">
		<StatCard
			class="max-sm:p-4"
			titulo="Alunos ativos"
			valor={formatarNumero(painel.alunos_ativos)}
			icone="usuarios"
			meta="no período"
		/>
		<StatCard
			class="max-sm:p-4"
			titulo="Perguntas"
			valor={formatarNumero(painel.perguntas)}
			icone="chat"
			tom="lavender"
			meta="feitas ao tutor"
		/>
		<StatCard
			class="max-sm:p-4"
			titulo="Respostas sem fonte"
			valor={formatarNumero(painel.respostas_sem_fonte)}
			icone="documento"
			meta="o material não cobriu"
		/>
		<StatCard
			class="max-sm:p-4"
			titulo="Avaliações úteis"
			valor={formatarNumero(painel.avaliacoes_positivas)}
			icone="check"
			tom="accent"
			meta="de {formatarNumero(avaliacoes)} avaliações"
		/>
	</div>

	<div class="grid gap-3 md:gap-4 lg:grid-cols-3">
		<BarChartCard
			class="lg:col-span-2"
			titulo="Perguntas por dia"
			subtitulo="Últimos {painel.dias} dias"
			dados={barras}
			vazio="Nenhuma pergunta no período."
		/>
		<DonutCard
			titulo="Assuntos mais perguntados"
			subtitulo="Onde a turma mais tem dúvida"
			dados={fatias}
			vazio="Ainda não há assuntos identificados."
		/>
	</div>

	<div class="grid gap-3 md:gap-4 lg:grid-cols-2">
		<ListCard titulo="Perguntas sem fonte" subtitulo="O material não trouxe base para responder">
			{#each painel.sem_fonte as p, i (i)}
				<LinhaLista
					titulo={p.pergunta}
					descricao={p.assunto ?? p.pergunta_reescrita}
					icone="alerta"
				>
					{#snippet fim()}{formatarDiaMes(p.data)}{/snippet}
				</LinhaLista>
			{:else}
				<li class="py-6 text-sm text-ink-2">Nenhuma pergunta ficou sem fonte no período.</li>
			{/each}
		</ListCard>

		<ListCard
			titulo="Respostas avaliadas como não úteis"
			subtitulo="Candidatas a melhorar o material"
		>
			{#each painel.avaliadas_negativamente as r, i (i)}
				<LinhaLista
					titulo={r.pergunta ?? r.resposta}
					descricao={r.pergunta ? r.resposta : null}
					icone="chat"
				>
					{#snippet fim()}{formatarDiaMes(r.data)}{/snippet}
				</LinhaLista>
			{:else}
				<li class="py-6 text-sm text-ink-2">Nenhuma resposta foi avaliada como não útil.</li>
			{/each}
		</ListCard>
	</div>
</div>
