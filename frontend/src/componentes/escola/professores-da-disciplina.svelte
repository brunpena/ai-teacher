<script lang="ts">
	import { Botao, Card, Selecao } from '#componentes/ui/index.ts';
	import type { Membro, Professor } from '#tipos/index.ts';

	/**
	 * Professores de uma disciplina (UC-09, RF-14): lista com remoção e seletor entre os
	 * membros ativos com papel professor que ainda não estão nela.
	 */
	let {
		professores,
		candidatos,
		ocupado = false,
		desabilitado = false,
		onatribuir,
		onremover,
		sufixoId = ''
	}: {
		sufixoId?: string;
		professores: Professor[];
		candidatos: Membro[];
		ocupado?: boolean;
		desabilitado?: boolean;
		onatribuir: (usuarioId: string) => Promise<boolean>;
		onremover: (usuarioId: string) => Promise<boolean>;
	} = $props();

	let escolhido = $state('');

	const disponiveis = $derived(
		candidatos.filter(
			(m) =>
				m.papel === 'professor' &&
				m.ativo &&
				!professores.some((p) => p.usuario_id === m.usuario_id)
		)
	);

	async function atribuir(evento: SubmitEvent) {
		evento.preventDefault();
		if (!escolhido) return;
		if (await onatribuir(escolhido)) escolhido = '';
	}
</script>

<Card class="flex flex-col gap-4 max-sm:p-4">
	<h2 class="text-[15px] font-semibold text-ink">Professores</h2>

	{#if professores.length === 0}
		<p class="text-sm text-ink-2">Nenhum professor atribuído ainda.</p>
	{:else}
		<ul class="divide-y divide-line">
			{#each professores as p (p.usuario_id)}
				<li class="flex items-center justify-between gap-3 py-3">
					<span class="min-w-0">
						<span class="block truncate text-sm font-medium text-ink">{p.nome}</span>
						{#if p.email}<span class="block truncate text-xs text-ink-2">{p.email}</span>{/if}
					</span>
					<Botao
						variante="secundario"
						class="h-11 shrink-0 px-4 sm:h-9"
						aria-label="Remover {p.nome} da disciplina"
						disabled={ocupado || desabilitado}
						onclick={() => onremover(p.usuario_id)}
					>
						Remover
					</Botao>
				</li>
			{/each}
		</ul>
	{/if}

	<form onsubmit={atribuir} class="flex flex-col gap-3 sm:flex-row sm:items-end">
		<Selecao
			id="atribuir-professor{sufixoId}"
			rotulo="Atribuir professor"
			bind:value={escolhido}
			class="flex-1"
			disabled={desabilitado || disponiveis.length === 0}
		>
			<option value="">
				{disponiveis.length === 0 ? 'Nenhum professor disponível' : 'Escolha um professor'}
			</option>
			{#each disponiveis as m (m.usuario_id)}
				<option value={m.usuario_id}>{m.nome} · {m.email}</option>
			{/each}
		</Selecao>
		<Botao
			type="submit"
			class="shrink-0"
			carregando={ocupado}
			disabled={!escolhido || desabilitado}
		>
			Atribuir
		</Botao>
	</form>
</Card>
