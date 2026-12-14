<script lang="ts">
	import { Aviso, Badge, Botao, Card, EstadoVazio, Modal } from '#componentes/ui/index.ts';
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
		if (confirmando) await l.remover(confirmando);
		modalAberto = false;
	}

	const data = (iso: string) => new Date(iso).toLocaleDateString('pt-BR');
	const filtros = $derived([
		{ valor: 'ativos' as const, rotulo: `Ativos (${l.totalAtivos})` },
		{ valor: 'removidos' as const, rotulo: `Removidos (${l.totalRemovidos})` }
	]);
</script>

<Card semPadding>
	<header class="flex flex-wrap items-center justify-between gap-3 px-5 pt-5 pb-3 sm:px-6 sm:pt-6">
		<div>
			<h2 class="text-[15px] font-semibold text-ink">Alunos</h2>
			<p class="mt-0.5 text-xs text-ink-2">
				Quem foi removido perde o acesso ao tutor; as conversas ficam guardadas.
			</p>
		</div>
		<div role="group" aria-label="Filtrar alunos" class="flex gap-1 rounded-full bg-muted p-1">
			{#each filtros as f (f.valor)}
				<button
					type="button"
					aria-pressed={l.filtro === f.valor}
					onclick={() => (l.filtro = f.valor)}
					class={[
						'rounded-full px-3.5 py-1.5 text-xs font-medium transition-colors duration-150 ease-out',
						'focus-visible:ring-2 focus-visible:ring-primary focus-visible:outline-none',
						l.filtro === f.valor ? 'bg-strong text-strong-ink' : 'text-ink-2 hover:text-ink'
					]}
				>
					{f.rotulo}
				</button>
			{/each}
		</div>
	</header>

	{#if l.erro}
		<div class="px-5 pb-3 sm:px-6"><Aviso>{l.erro}</Aviso></div>
	{/if}

	{#if l.visiveis.length === 0}
		<div class="px-5 pb-6 sm:px-6">
			<EstadoVazio
				class="shadow-none"
				titulo={l.filtro === 'ativos' ? 'Nenhum aluno ainda' : 'Nenhum aluno removido'}
				descricao={l.filtro === 'ativos'
					? 'Compartilhe o código e a senha para os alunos entrarem.'
					: 'Alunos removidos aparecem aqui e podem ser readmitidos.'}
			/>
		</div>
	{:else}
		<ul class="divide-y divide-line px-5 pb-2 sm:px-6">
			{#each l.visiveis as aluno (aluno.usuario_id)}
				<li class="flex min-h-14 flex-wrap items-center gap-3 py-2">
					<div class="min-w-0 flex-1">
						<p class="truncate text-sm font-medium text-ink">{aluno.nome}</p>
						<p class="truncate text-xs text-ink-2">{aluno.email}</p>
					</div>
					<span class="text-xs text-ink-3 tabular-nums">
						{aluno.ativa
							? `Entrou em ${data(aluno.entrou_em)}`
							: `Removido em ${data(aluno.removida_em ?? aluno.entrou_em)}`}
					</span>
					{#if !aluno.ativa}<Badge>Removido</Badge>{/if}
					{#if aluno.ativa}
						<Botao
							variante="ghost"
							class="h-9 px-4"
							carregando={l.ocupado === aluno.usuario_id}
							aria-label={`Remover ${aluno.nome}`}
							onclick={() => pedirRemocao(aluno)}
						>
							Remover
						</Botao>
					{:else}
						<Botao
							variante="secundario"
							class="h-9 px-4"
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
>
	<p class="text-sm text-ink-2">
		As conversas continuam guardadas. Você pode readmitir o aluno depois.
	</p>
	{#snippet rodape()}
		<Botao variante="ghost" onclick={() => (modalAberto = false)}>Cancelar</Botao>
		<Botao onclick={confirmarRemocao}>Remover aluno</Botao>
	{/snippet}
</Modal>
