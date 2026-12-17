<script lang="ts">
	import {
		Badge,
		Botao,
		EstadoVazio,
		LinhaGerenciavel,
		ListCard,
		Modal,
		Selecao
	} from '#componentes/ui/index.ts';
	import { ROTULO_PAPEL, contar, formatarData } from '#lib/formatadores.ts';
	import type { Membro } from '#tipos/index.ts';

	/**
	 * Membros da escola (UC-08, RF-16): filtro por papel e situação; desativar com confirmação
	 * (o histórico é mantido) e reativar. No mobile cada linha vira um card.
	 */
	let {
		membros,
		usuarioAtualId,
		ocupado = null,
		ondesativar,
		onreativar,
		sufixoId = ''
	}: {
		/** Evita ids repetidos quando o componente aparece duas vezes (vitrine /design). */
		sufixoId?: string;
		membros: Membro[];
		usuarioAtualId: string;
		ocupado?: string | null;
		ondesativar: (usuarioId: string) => Promise<boolean>;
		onreativar: (usuarioId: string) => Promise<boolean>;
	} = $props();

	let papel = $state('');
	let situacao = $state('ativos');
	let alvo = $state<Membro | null>(null);
	let confirmando = $state(false);

	const filtrados = $derived(
		membros.filter(
			(m) =>
				(!papel || m.papel === papel) &&
				(situacao === 'todos' || (situacao === 'ativos' ? m.ativo : !m.ativo))
		)
	);

	// Guarda o último nome para o título não piscar "membro" enquanto o modal fecha.
	let nomeAlvo = $state('membro');
	$effect(() => {
		if (alvo) nomeAlvo = alvo.nome;
	});

	async function confirmar() {
		if (!alvo) return;
		confirmando = true;
		const ok = await ondesativar(alvo.usuario_id);
		confirmando = false;
		if (ok) alvo = null;
	}
</script>

<div class="flex flex-col gap-3 md:gap-4">
	<div class="grid gap-3 sm:max-w-md sm:grid-cols-2">
		<Selecao id="filtro-papel{sufixoId}" rotulo="Papel" bind:value={papel}>
			<option value="">Todos</option>
			<option value="admin">Administradores</option>
			<option value="professor">Professores</option>
			<option value="aluno">Alunos</option>
		</Selecao>
		<Selecao id="filtro-situacao{sufixoId}" rotulo="Situação" bind:value={situacao}>
			<option value="ativos">Ativos</option>
			<option value="inativos">Inativos</option>
			<option value="todos">Todos</option>
		</Selecao>
	</div>

	{#if filtrados.length === 0}
		<EstadoVazio
			titulo="Nenhum membro encontrado"
			descricao="Ajuste os filtros ou convide pessoas para a escola."
		/>
	{:else}
		<ListCard contagem={contar(filtrados.length, 'membro', 'membros')}>
			{#each filtrados as m (m.usuario_id)}
				{@const sou_eu = m.usuario_id === usuarioAtualId}
				<LinhaGerenciavel>
					{#snippet principal()}
						<p class="text-sm font-medium wrap-anywhere text-ink sm:truncate">
							{m.nome}{#if sou_eu}<span class="text-ink-2"> (você)</span>{/if}
						</p>
						<p class="text-xs wrap-anywhere text-ink-2 sm:truncate">{m.email}</p>
						<p class="text-xs text-ink-2 tabular-nums">Desde {formatarData(m.criado_em)}</p>
					{/snippet}
					{#snippet selos()}
						<Badge variante="primary">{ROTULO_PAPEL[m.papel] ?? m.papel}</Badge>
						<Badge variante={m.ativo ? 'accent' : 'neutra'}>
							{m.ativo ? 'Ativo' : 'Inativo'}
						</Badge>
					{/snippet}
					{#snippet acao()}
						{#if !sou_eu}
							{#if m.ativo}
								<Botao
									variante="secundario"
									class="h-11 shrink-0 px-4 sm:h-9"
									aria-label="Desativar {m.nome}"
									disabled={ocupado !== null}
									onclick={() => (alvo = m)}
								>
									Desativar
								</Botao>
							{:else}
								<Botao
									variante="secundario"
									class="h-11 shrink-0 px-4 sm:h-9"
									aria-label="Reativar {m.nome}"
									carregando={ocupado === m.usuario_id}
									disabled={ocupado !== null && ocupado !== m.usuario_id}
									onclick={() => onreativar(m.usuario_id)}
								>
									Reativar
								</Botao>
							{/if}
						{/if}
					{/snippet}
				</LinhaGerenciavel>
			{/each}
		</ListCard>
	{/if}
</div>

<Modal
	aberto={alvo !== null}
	onfechar={() => (alvo = null)}
	titulo="Desativar {nomeAlvo}?"
	descricao="A pessoa perde o acesso a esta escola. O histórico de conversas e de uso é mantido, e você pode reativá-la quando quiser."
	acao={{ rotulo: 'Desativar', variante: 'perigo', carregando: confirmando, onclick: confirmar }}
/>
