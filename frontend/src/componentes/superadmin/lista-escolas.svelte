<script lang="ts">
	import { Badge, EstadoVazio, Icone, ListCard } from '#componentes/ui/index.ts';
	import { formatarData } from '#lib/formatadores.ts';
	import type { EscolaNaLista } from '#tipos/index.ts';

	/**
	 * Escolas da plataforma no painel do superadmin (UC-06, RF-10). Cada linha mostra o
	 * subdomínio, a situação do primeiro admin, a data de cadastro e se a escola está ativa.
	 * A situação do admin vai num badge (e não no fim de uma descrição truncada) para
	 * continuar visível no mobile.
	 */
	let { escolas }: { escolas: EscolaNaLista[] } = $props();

	function situacaoAdmin(escola: EscolaNaLista): {
		texto: string;
		variante: 'neutra' | 'primary' | 'danger';
	} {
		if (escola.admins > 0) return { texto: 'Admin já entrou', variante: 'neutra' };
		if (escola.convites_admin_pendentes > 0)
			return { texto: 'Convite do admin pendente', variante: 'primary' };
		return { texto: 'Sem admin', variante: 'danger' };
	}
</script>

{#if escolas.length === 0}
	<EstadoVazio
		titulo="Nenhuma escola cadastrada"
		descricao="Cadastre a primeira escola para convidar o admin por e-mail."
	/>
{:else}
	<ListCard
		titulo="Escolas"
		subtitulo={escolas.length === 1 ? '1 escola' : `${escolas.length} escolas`}
	>
		{#each escolas as escola (escola.id)}
			{@const admin = situacaoAdmin(escola)}
			<li class="flex items-start gap-3 py-3.5">
				<span
					class="grid size-9 shrink-0 place-items-center rounded-tile bg-muted text-ink-2 max-[359px]:hidden"
				>
					<Icone nome="escola" tamanho={18} />
				</span>
				<div class="flex min-w-0 flex-1 flex-col gap-2">
					<div class="flex items-start justify-between gap-3">
						<div class="min-w-0">
							<p class="truncate text-sm font-medium text-ink">{escola.nome}</p>
							<p class="truncate text-xs text-ink-2">{escola.slug}</p>
						</div>
						<Badge variante={escola.ativa ? 'accent' : 'neutra'}>
							{escola.ativa ? 'Ativa' : 'Suspensa'}
						</Badge>
					</div>
					<div class="flex flex-wrap items-center gap-x-3 gap-y-1.5">
						<Badge variante={admin.variante}>{admin.texto}</Badge>
						<span class="text-xs text-ink-2 tabular-nums">
							Criada em {formatarData(escola.criado_em)}
						</span>
					</div>
				</div>
			</li>
		{/each}
	</ListCard>
{/if}
