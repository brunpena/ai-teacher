<script lang="ts">
	import AreaEnvio from '#componentes/materiais/area-envio.svelte';
	import AvisoSemMaterial from '#componentes/materiais/aviso-sem-material.svelte';
	import ItemEnvio from '#componentes/materiais/item-envio.svelte';
	import ItemMaterial from '#componentes/materiais/item-material.svelte';
	import ModalRemoverMaterial from '#componentes/materiais/modal-remover-material.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { Aviso, Card, EstadoVazio, ListCard } from '#componentes/ui/index.ts';
	import { useMateriais } from '#hooks/use-materiais.svelte.ts';
	import type { TipoMaterial } from '#tipos/materiais.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	// svelte-ignore state_referenced_locally
	const m = useMateriais(data.disciplinaId, data.materiais);
	let tipo = $state<TipoMaterial>('slide');
</script>

<div class="flex flex-col gap-6 pt-6">
	<PageHeader
		titulo="Materiais"
		subtitulo="Os arquivos que alimentam o tutor. O tutor só responde com o que estiver aqui."
	/>

	{#if data.falhou}
		<Aviso>Não foi possível carregar os materiais. Recarregue a página.</Aviso>
	{/if}

	{#if !data.falhou && !m.temPronto}
		<AvisoSemMaterial />
	{/if}

	<Card>
		<AreaEnvio
			bind:tipo
			onselecionar={(arquivos: File[], t: TipoMaterial) => m.enviar(arquivos, t)}
		/>
	</Card>

	{#if m.envios.length}
		<ListCard titulo="Enviando" subtitulo="Não feche a página até terminar.">
			{#each m.envios as envio (envio.chave)}
				<ItemEnvio {envio} ondescartar={m.descartarEnvio} />
			{/each}
		</ListCard>
	{/if}

	{#if m.materiais.length}
		<ListCard
			titulo="Materiais da disciplina"
			subtitulo={m.emProcessamento ? 'Atualizando o status automaticamente…' : null}
		>
			{#each m.materiais as material (material.id)}
				<ItemMaterial {material} onremover={m.pedirRemocao} />
			{/each}
		</ListCard>
	{:else if !data.falhou && !m.envios.length}
		<EstadoVazio
			titulo="Nenhum material ainda"
			descricao="Envie slides, apostilas ou listas para o tutor passar a responder com o seu conteúdo."
		/>
	{/if}
</div>

<ModalRemoverMaterial
	material={m.paraRemover}
	removendo={m.removendo}
	onconfirmar={m.confirmarRemocao}
	oncancelar={m.cancelarRemocao}
/>
