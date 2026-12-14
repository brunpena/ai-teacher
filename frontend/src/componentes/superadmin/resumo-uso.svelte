<script lang="ts">
	import { StatCard } from '#componentes/ui/index.ts';
	import { formatarNumero } from '#lib/formatadores.ts';
	import type { UsoPorEscola } from '#tipos/index.ts';

	/**
	 * Totais do período (RNF-11): tokens de IA, alunos ativos e tokens por aluno ativo,
	 * somados de todas as escolas. Não mostra nada que identifique aluno (RN-08).
	 */
	let { uso }: { uso: UsoPorEscola } = $props();

	const tokensTotal = $derived(
		uso.escolas.reduce((soma, e) => soma + e.tokens_entrada + e.tokens_saida, 0)
	);
	const alunosTotal = $derived(uso.escolas.reduce((soma, e) => soma + e.alunos_ativos, 0));
	const porAluno = $derived(alunosTotal > 0 ? Math.round(tokensTotal / alunosTotal) : null);
</script>

<div class="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
	<StatCard
		titulo="Tokens de IA"
		valor={formatarNumero(tokensTotal)}
		icone="chat"
		meta="entrada e saída, todas as escolas"
	/>
	<StatCard
		titulo="Alunos ativos"
		valor={formatarNumero(alunosTotal)}
		icone="usuarios"
		tom="lavender"
		meta="no período"
	/>
	<StatCard
		titulo="Tokens por aluno ativo"
		valor={formatarNumero(porAluno)}
		icone="grafico"
		tom="accent"
		meta="média no período"
	/>
</div>
