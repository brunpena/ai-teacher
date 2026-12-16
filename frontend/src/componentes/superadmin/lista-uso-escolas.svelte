<script lang="ts">
	import { EstadoVazio, LinhaLista, ListCard } from '#componentes/ui/index.ts';
	import { formatarDataDoDia, formatarNumero } from '#lib/formatadores.ts';
	import type { UsoDaEscola, UsoPorEscola } from '#tipos/index.ts';

	/**
	 * Uso de cada escola no período, do maior para o menor consumo de tokens (RNF-11).
	 * Os números ficam numa coluna à direita (total em cima, por aluno embaixo) para a linha
	 * caber no mobile sem esconder o nome da escola. Só contagens, nada identifica aluno (RN-08).
	 */
	let { uso }: { uso: UsoPorEscola } = $props();

	const total = (e: UsoDaEscola) => e.tokens_entrada + e.tokens_saida;
	const ordenadas = $derived([...uso.escolas].sort((a, b) => total(b) - total(a)));
</script>

{#if ordenadas.length === 0}
	<EstadoVazio
		titulo="Nenhuma escola no painel"
		descricao="Cadastre uma escola para ver o uso aqui."
	/>
{:else}
	<ListCard
		titulo="Uso por escola"
		subtitulo="De {formatarDataDoDia(uso.desde)} a {formatarDataDoDia(uso.ate)}"
	>
		{#each ordenadas as escola (escola.escola_id)}
			<LinhaLista titulo={escola.nome} descricao={escola.slug} icone="escola" class="py-3">
				{#snippet abaixo()}
					<p class="text-xs text-ink-2 tabular-nums">
						{formatarNumero(escola.alunos_ativos)}
						{escola.alunos_ativos === 1 ? 'aluno ativo' : 'alunos ativos'}
					</p>
				{/snippet}
				{#snippet fim()}
					<span class="flex flex-col items-end text-right">
						<span class="font-display text-base font-bold text-ink tabular-nums">
							{formatarNumero(total(escola))}
						</span>
						<span>tokens</span>
						<span>{formatarNumero(escola.tokens_por_aluno_ativo)} por aluno</span>
					</span>
				{/snippet}
			</LinhaLista>
		{/each}
	</ListCard>
{/if}
