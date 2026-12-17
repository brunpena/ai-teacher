<script lang="ts">
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import BarChartCard from '#componentes/dashboard/bar-chart-card.svelte';
	import DonutCard from '#componentes/dashboard/donut-card.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { Abas, LinhaLista, ListCard, StatCard } from '#componentes/ui/index.ts';
	import { formatarData, formatarDiaMes, formatarNumero } from '#lib/formatadores.ts';
	import { PERIODOS_PAINEL_DIAS } from '#lib/periodos.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
	const painel = $derived(data.painel);

	const barras = $derived(
		painel.perguntas_por_dia.map((d) => ({
			rotulo: formatarDiaMes(d.data),
			detalhe: formatarData(d.data),
			valor: d.perguntas
		}))
	);
	const fatias = $derived(painel.assuntos.map((a) => ({ rotulo: a.assunto, valor: a.perguntas })));
	const hrefPeriodo = (dias: number) =>
		`${resolve('/(professor)/disciplinas/[id]/painel', { id: page.params.id ?? '' })}?dias=${dias}`;
	const periodos = $derived(
		PERIODOS_PAINEL_DIAS.map((dias) => ({ rotulo: `${dias} dias`, href: hrefPeriodo(dias) }))
	);
	const avaliacoes = $derived(painel.avaliacoes_positivas + painel.avaliacoes_negativas);
</script>

<div class="flex flex-col gap-4 md:gap-6">
	<PageHeader
		titulo={data.disciplina.nome}
		subtitulo="Perguntas e dúvidas da turma nos últimos {painel.dias} dias, sem identificar alunos."
	>
		{#snippet acoes()}
			<Abas itens={periodos} ativo={hrefPeriodo(painel.dias)} rotulo="Período do painel" />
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
			icone="conversa"
			tom="lavender"
			meta="feitas ao tutor"
		/>
		<StatCard
			class="max-sm:p-4"
			titulo="Respostas sem fonte"
			valor={formatarNumero(painel.respostas_sem_fonte)}
			icone="sem-fonte"
			meta="o material não cobriu"
		/>
		<StatCard
			class="max-sm:p-4"
			titulo="Avaliações úteis"
			valor={formatarNumero(painel.avaliacoes_positivas)}
			icone="polegar-cima"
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
					icone="conversa"
				>
					{#snippet fim()}{formatarDiaMes(r.data)}{/snippet}
				</LinhaLista>
			{:else}
				<li class="py-6 text-sm text-ink-2">Nenhuma resposta foi avaliada como não útil.</li>
			{/each}
		</ListCard>
	</div>
</div>
