<script lang="ts">
	import {
		Abas,
		Aviso,
		Badge,
		Botao,
		CabecalhoCard,
		Card,
		EstadoVazio,
		Modal
	} from '#componentes/ui/index.ts';
	import type { FiltroAlunos } from '#hooks/use-alunos-disciplina.svelte.ts';
	import { formatarData } from '#lib/formatadores.ts';
	import { useAlunosDisciplina } from '#hooks/use-alunos-disciplina.svelte.ts';
	import type { AlunoDisciplina } from '#tipos/index.ts';

	/** Alunos da disciplina, com remover (com confirmação) e readmitir (RF-45). */
	let {
		disciplinaId,
		alunosIniciais
	}: { disciplinaId: string; alunosIniciais: AlunoDisciplina[] } = $props();

	// svelte-ignore state_referenced_locally
	const l = useAlunosDisciplina(() => disciplinaId, alunosIniciais);

	let confirmando = $state<AlunoDisciplina | null>(null);
	let modalAberto = $state(false);

	function pedirRemocao(aluno: AlunoDisciplina) {
		confirmando = aluno;
		modalAberto = true;
	}

	async function confirmarRemocao() {
		if (!confirmando || l.ocupado) return;
		await l.remover(confirmando);
		modalAberto = false;
	}

	const quando = (aluno: AlunoDisciplina) =>
		aluno.ativa
			? `Entrou em ${formatarData(aluno.entrou_em)}`
			: `Removido em ${formatarData(aluno.removida_em ?? aluno.entrou_em)}`;
	const filtros = $derived([
		{ valor: 'ativos', rotulo: `Ativos (${l.totalAtivos})` },
		{ valor: 'removidos', rotulo: `Removidos (${l.totalRemovidos})` }
	]);
</script>

<Card semPadding>
	<CabecalhoCard
		titulo="Alunos"
		subtitulo="Quem foi removido perde o acesso ao tutor; as conversas ficam guardadas."
		class="items-center px-4 pt-4 pb-3 sm:px-6 sm:pt-6"
	>
		{#snippet acoes()}
			<Abas
				itens={filtros}
				ativo={l.filtro}
				onselecionar={(v) => (l.filtro = v as FiltroAlunos)}
				rotulo="Filtrar alunos"
				fundo="muted"
				cheia
				class="max-sm:w-full"
			/>
		{/snippet}
	</CabecalhoCard>

	{#if l.erro}
		<div class="px-4 pb-3 sm:px-6"><Aviso>{l.erro}</Aviso></div>
	{/if}

	{#if l.visiveis.length === 0}
		<div class="px-4 pb-4 sm:px-6 sm:pb-6">
			<EstadoVazio
				class="shadow-none"
				titulo={l.filtro === 'ativos' ? 'Nenhum aluno ainda' : 'Nenhum aluno removido'}
				descricao={l.filtro === 'ativos'
					? 'Compartilhe o código e a senha para os alunos entrarem.'
					: 'Alunos removidos aparecem aqui e podem ser readmitidos.'}
			/>
		</div>
	{:else}
		<ul class="divide-y divide-line px-4 pb-2 sm:px-6">
			{#each l.visiveis as aluno (aluno.usuario_id)}
				<li class="flex min-h-14 items-center gap-3 py-2">
					<div class="min-w-0 flex-1">
						<p class="truncate text-sm font-medium text-ink">{aluno.nome}</p>
						<p class="truncate text-xs text-ink-2">{aluno.email}</p>
						<!-- No celular a data vai para baixo do e-mail, para o nome não sumir -->
						<p class="mt-0.5 truncate text-xs text-ink-3 tabular-nums sm:hidden">{quando(aluno)}</p>
					</div>
					<span class="hidden text-xs text-ink-3 tabular-nums sm:inline">{quando(aluno)}</span>
					{#if !aluno.ativa}<Badge class="max-sm:hidden">Removido</Badge>{/if}
					{#if aluno.ativa}
						<Botao
							variante="ghost"
							class="shrink-0 max-sm:h-11 max-sm:px-4 sm:h-9 sm:px-4"
							carregando={l.ocupado === aluno.usuario_id}
							aria-label={`Remover ${aluno.nome}`}
							onclick={() => pedirRemocao(aluno)}
						>
							Remover
						</Botao>
					{:else}
						<Botao
							variante="secundario"
							class="shrink-0 max-sm:h-11 max-sm:px-4 sm:h-9 sm:px-4"
							carregando={l.ocupado === aluno.usuario_id}
							aria-label={`Readmitir ${aluno.nome}`}
							onclick={() => l.readmitir(aluno)}
						>
							Readmitir
						</Botao>
					{/if}
				</li>
			{/each}
		</ul>
	{/if}
</Card>

<Modal
	bind:aberto={modalAberto}
	titulo="Remover aluno?"
	descricao={confirmando ? `${confirmando.nome} deixa de acessar o tutor desta disciplina.` : null}
	acao={{ rotulo: 'Remover aluno', carregando: l.ocupado !== null, onclick: confirmarRemocao }}
>
	<p class="text-sm text-ink-2">
		As conversas continuam guardadas. Você pode readmitir o aluno depois.
	</p>
</Modal>
