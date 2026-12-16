<script lang="ts">
	import { EstadoVazio, Icone, ListCard } from '#componentes/ui/index.ts';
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
			<li class="flex min-h-14 items-center gap-3 py-3">
				<span
					class="grid size-9 shrink-0 place-items-center rounded-tile bg-muted text-ink-2 max-[359px]:hidden"
				>
					<Icone nome="escola" tamanho={18} />
				</span>
				<span class="min-w-0 flex-1">
					<span class="block truncate text-sm font-medium text-ink">{escola.nome}</span>
					<span class="block truncate text-xs text-ink-2">{escola.slug}</span>
					<span class="block text-xs text-ink-2 tabular-nums">
						{formatarNumero(escola.alunos_ativos)}
						{escola.alunos_ativos === 1 ? 'aluno ativo' : 'alunos ativos'}
					</span>
				</span>
				<span class="flex shrink-0 flex-col items-end text-right">
					<span class="font-display text-base font-bold text-ink tabular-nums">
						{formatarNumero(total(escola))}
					</span>
					<span class="text-xs text-ink-2">tokens</span>
					<span class="text-xs text-ink-2 tabular-nums">
						{formatarNumero(escola.tokens_por_aluno_ativo)} por aluno
					</span>
				</span>
			</li>
		{/each}
	</ListCard>
{/if}
