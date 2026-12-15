<script lang="ts">
	import CartaoAcesso from '#componentes/disciplinas/cartao-acesso.svelte';
	import ListaAlunos from '#componentes/disciplinas/lista-alunos.svelte';
	import FormularioDisciplina from '#componentes/escola/formulario-disciplina.svelte';
	import ProfessoresDaDisciplina from '#componentes/escola/professores-da-disciplina.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { Aviso, Badge, Botao, Card } from '#componentes/ui/index.ts';
	import { useDisciplinaAdmin } from '#hooks/use-disciplinas-admin.svelte.ts';
	import type { DisciplinaCriar } from '#tipos/index.ts';
	import type { PageProps } from './$types';

	let { data, params }: PageProps = $props();

	const detalhe = useDisciplinaAdmin(() => data.disciplina);
	const d = $derived(detalhe.disciplina);

	async function salvar(dados: DisciplinaCriar) {
		return detalhe.atualizar(dados);
	}
</script>

<PageHeader titulo={d.nome} subtitulo={[d.codigo, d.periodo].filter(Boolean).join(' · ') || null}>
	{#snippet acoes()}
		<Badge variante={d.arquivada ? 'neutra' : 'accent'}>
			{d.arquivada ? 'Arquivada' : 'Ativa'}
		</Badge>
		<Botao href="/escola/disciplinas" variante="ghost">Voltar</Botao>
		{#if d.arquivada}
			<Botao variante="secundario" carregando={detalhe.ocupado} onclick={detalhe.desarquivar}>
				Desarquivar
			</Botao>
		{:else}
			<Botao variante="secundario" carregando={detalhe.ocupado} onclick={detalhe.arquivar}>
				Arquivar
			</Botao>
		{/if}
	{/snippet}
</PageHeader>

{#if d.arquivada}
	<Aviso tipo="info">
		Esta disciplina está arquivada e só pode ser lida. Desarquive para editar ou mudar professores.
	</Aviso>
{/if}

<div class="grid items-start gap-3 md:gap-4 lg:grid-cols-2">
	<Card class="flex flex-col gap-4 max-sm:p-4">
		<h2 class="text-[15px] font-semibold text-ink">Dados da disciplina</h2>
		{#key d.id + d.arquivada}
			<FormularioDisciplina
				inicial={d}
				idBase="editar-disciplina"
				rotuloEnviar="Salvar alterações"
				salvando={detalhe.salvando}
				desabilitado={d.arquivada}
				onenviar={salvar}
			/>
		{/key}
	</Card>

	<ProfessoresDaDisciplina
		professores={d.professores}
		candidatos={data.professoresDaEscola}
		ocupado={detalhe.ocupado}
		desabilitado={d.arquivada}
		onatribuir={detalhe.atribuirProfessor}
		onremover={detalhe.removerProfessor}
	/>
</div>

<section class="mt-2 flex flex-col gap-3 md:mt-4 md:gap-4" aria-labelledby="titulo-acesso-e-alunos">
	<h2 id="titulo-acesso-e-alunos" class="font-display text-xl font-bold tracking-[-0.02em] text-ink">
		Acesso e alunos
	</h2>
	{#key params.id}
		<CartaoAcesso disciplinaId={params.id} acessoInicial={data.acesso} />
		<ListaAlunos disciplinaId={params.id} alunosIniciais={data.alunos} />
	{/key}
</section>
