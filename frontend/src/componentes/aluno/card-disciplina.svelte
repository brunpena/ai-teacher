<script lang="ts">
	import { Badge, Icone } from '#componentes/ui/index.ts';
	import type { DisciplinaDetalhe } from '#tipos/index.ts';

	/**
	 * Card de uma disciplina do aluno (UC-17, RF-28): nome, professor e período.
	 * O card inteiro é o link para a conversa com o tutor. Um acento forte só: o tile do ícone.
	 */
	let { disciplina }: { disciplina: DisciplinaDetalhe } = $props();

	const professores = $derived(disciplina.professores.map((p) => p.nome).join(', '));
</script>

<a
	href="/minhas-disciplinas/{disciplina.id}"
	class="group flex flex-col gap-4 rounded-card border border-line bg-card p-4 shadow-card transition-shadow duration-200 ease-out hover:shadow-card-hover focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none motion-reduce:transition-none sm:p-6"
>
	<div class="flex items-start justify-between gap-3">
		<span
			class="grid size-10 place-items-center rounded-tile bg-primary-soft text-primary-soft-ink"
		>
			<Icone nome="disciplina" tamanho={20} />
		</span>
		{#if !disciplina.tutor_liberado}
			<Badge>Tutor em preparação</Badge>
		{/if}
	</div>

	<div class="min-w-0">
		<h2 class="text-[15px] font-semibold break-words text-ink">{disciplina.nome}</h2>
		<p class="mt-1 text-sm text-ink-2">
			{professores ? `Prof. ${professores}` : 'Professor não informado'}
		</p>
	</div>

	<div class="mt-auto flex items-center justify-between gap-3 text-xs text-ink-3">
		<span>{disciplina.periodo ?? 'Sem período'}</span>
		<span
			class="inline-flex items-center gap-1 font-medium text-ink-2 transition-colors duration-150 ease-out group-hover:text-ink"
		>
			Abrir
			<Icone nome="seta-direita" tamanho={14} />
		</span>
	</div>
</a>
