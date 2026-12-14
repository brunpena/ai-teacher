<script lang="ts">
	import { Badge, EstadoVazio, LinhaLista, ListCard } from '#componentes/ui/index.ts';
	import { formatarData } from '#lib/formatadores.ts';
	import type { EscolaNaLista } from '#tipos/index.ts';

	/**
	 * Escolas da plataforma no painel do superadmin (UC-06, RF-10). Cada linha mostra o
	 * subdomínio, a situação do primeiro admin, a data de cadastro e se a escola está ativa.
	 */
	let { escolas }: { escolas: EscolaNaLista[] } = $props();

	function situacaoAdmin(escola: EscolaNaLista): string {
		if (escola.admins > 0) return 'admin já entrou';
		if (escola.convites_admin_pendentes > 0) return 'convite do admin pendente';
		return 'sem admin';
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
			<LinhaLista
				titulo={escola.nome}
				descricao="{escola.slug} · {situacaoAdmin(escola)} · criada em {formatarData(
					escola.criado_em
				)}"
				icone="escola"
			>
				{#snippet fim()}
					<Badge variante={escola.ativa ? 'accent' : 'neutra'}>
						{escola.ativa ? 'Ativa' : 'Suspensa'}
					</Badge>
				{/snippet}
			</LinhaLista>
		{/each}
	</ListCard>
{/if}
