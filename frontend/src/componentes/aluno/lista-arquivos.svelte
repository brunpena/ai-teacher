<script lang="ts">
	import { Aviso, Badge, EstadoVazio, LinhaLista, ListCard } from '#componentes/ui/index.ts';
	import { formatarDataAbreviada, formatarTamanho } from '#lib/formatadores.ts';
	import { ROTA_SECAO_ALUNO, SECOES_ALUNO } from '#lib/materiais.ts';
	import type { MaterialPublicado, SecaoAluno } from '#tipos/materiais.ts';

	/**
	 * Arquivos de uma aba do aluno (UC-26): listas, materiais de acompanhamento ou provas
	 * liberadas. Cada linha abre o arquivo com o aivo ao lado (UC-27).
	 */
	let {
		disciplinaId,
		arquivos,
		secao,
		falhou = false
	}: {
		disciplinaId: string;
		arquivos: MaterialPublicado[];
		secao: SecaoAluno;
		falhou?: boolean;
	} = $props();

	const daSecao = $derived(arquivos.filter((a) => a.secoes.includes(secao)));

	function descricao(arquivo: MaterialPublicado): string {
		const paginas = arquivo.paginas
			? `${arquivo.paginas} ${arquivo.paginas === 1 ? 'página' : 'páginas'}`
			: null;
		return [
			paginas,
			formatarTamanho(arquivo.tamanho_bytes),
			formatarDataAbreviada(arquivo.criado_em)
		]
			.filter(Boolean)
			.join(' · ');
	}
</script>

{#if falhou}
	<Aviso>Não foi possível carregar os arquivos. Recarregue a página.</Aviso>
{:else if daSecao.length}
	<ListCard
		titulo={SECOES_ALUNO[secao].rotulo}
		subtitulo={secao === 'listas'
			? 'Abra uma lista para resolver com o aivo ao lado.'
			: 'Abra para estudar. O aivo fica ao lado para tirar dúvidas.'}
	>
		{#each daSecao as arquivo (arquivo.id)}
			<LinhaLista
				titulo={arquivo.titulo}
				descricao={descricao(arquivo)}
				icone="documento"
				href="/minhas-disciplinas/{disciplinaId}/arquivos/{arquivo.id}?de={ROTA_SECAO_ALUNO[secao]}"
			>
				{#snippet fim()}
					{#if arquivo.tutor_conhece}
						<Badge variante="primary">O aivo conhece</Badge>
					{/if}
				{/snippet}
			</LinhaLista>
		{/each}
	</ListCard>
{:else}
	<EstadoVazio titulo="Nada por aqui ainda" descricao={SECOES_ALUNO[secao].vazio} />
{/if}
