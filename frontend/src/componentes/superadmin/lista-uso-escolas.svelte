<script lang="ts">
	import { EstadoVazio, LinhaLista, ListCard } from '#componentes/ui/index.ts';
	import { formatarDataCurta, formatarNumero } from '#lib/formatadores.ts';
	import type { UsoDaEscola, UsoPorEscola } from '#tipos/index.ts';

	/** Uso de cada escola no período, do maior para o menor consumo de tokens (RNF-11). */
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
		subtitulo="De {formatarDataCurta(uso.desde)} a {formatarDataCurta(uso.ate)}"
	>
		{#each ordenadas as escola (escola.escola_id)}
			<LinhaLista
				titulo={escola.nome}
				descricao="{escola.slug} · {formatarNumero(escola.alunos_ativos)} alunos ativos"
				icone="escola"
			>
				{#snippet fim()}
					<span class="font-display text-sm font-bold text-ink">
						{formatarNumero(total(escola))} tokens
					</span>
					<span>{formatarNumero(escola.tokens_por_aluno_ativo)} por aluno</span>
				{/snippet}
			</LinhaLista>
		{/each}
	</ListCard>
{/if}
