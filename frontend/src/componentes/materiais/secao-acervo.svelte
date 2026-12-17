<script lang="ts">
	import type { Snippet } from 'svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import {
		Aviso,
		Botao,
		CaixaMarcacao,
		Card,
		EstadoVazio,
		Icone,
		ListCard
	} from '#componentes/ui/index.ts';
	import { useMateriais } from '#hooks/use-materiais.svelte.ts';
	import { DESTINOS, destinosDoEnvio } from '#lib/materiais.ts';
	import type { Destino, Destinos, Material, TipoMaterial } from '#tipos/materiais.ts';
	import AreaEnvio from './area-envio.svelte';
	import ItemEnvio from './item-envio.svelte';
	import ItemMaterial from './item-material.svelte';
	import ModalAdicionarDoAcervo from './modal-adicionar-do-acervo.svelte';
	import ModalDestinosMaterial from './modal-destinos-material.svelte';
	import ModalRemoverMaterial from './modal-remover-material.svelte';

	/**
	 * Uma aba do acervo da disciplina (UC-13, UC-14, UC-25): material do tutor, listas,
	 * acompanhamento ou provas antigas. Todas mostram o mesmo acervo filtrado pelo destino:
	 * enviar aqui já liga o arquivo a esta aba, e "Adicionar do acervo" traz um arquivo que
	 * já foi enviado por outra, sem enviar de novo.
	 */
	let {
		disciplinaId,
		materiais: iniciais,
		falhou = false,
		destino,
		titulo,
		subtitulo,
		vazio,
		avisos
	}: {
		disciplinaId: string;
		materiais: Material[];
		falhou?: boolean;
		destino: Destino;
		titulo: string;
		subtitulo: string;
		vazio: string;
		/** Avisos acima do envio; recebe se há material do tutor pronto (RN-10). */
		avisos?: Snippet<[boolean]>;
	} = $props();

	const uid = $props.id();
	// O id e a aba não mudam sem recarregar a página: o hook é criado uma vez
	// svelte-ignore state_referenced_locally
	const m = useMateriais(disciplinaId, iniciais, destino, falhou);
	// svelte-ignore state_referenced_locally
	let tipo = $state<TipoMaterial>(DESTINOS[destino].tipoPadrao);
	let ligarAoTutor = $state(true);
	let provaVisivel = $state(false);
	let trazendo = $state(false);
	let configurando = $state<Material | null>(null);
	let salvandoDestinos = $state(false);

	const rotulo = $derived(DESTINOS[destino].rotulo);

	function enviar(arquivos: File[], t: TipoMaterial) {
		void m.enviar(arquivos, t, destinosDoEnvio(destino, ligarAoTutor, provaVisivel));
	}

	async function salvarDestinos(destinos: Destinos) {
		if (!configurando) return;
		salvandoDestinos = true;
		const ok = await m.mudarDestinos(configurando, destinos);
		salvandoDestinos = false;
		if (ok) configurando = null;
	}
</script>

<div class="flex flex-col gap-3 md:gap-6">
	<PageHeader {titulo} {subtitulo}>
		{#snippet acoes()}
			<Botao variante="secundario" onclick={() => (trazendo = true)}>
				<Icone nome="mais" tamanho={18} />
				Adicionar do acervo
			</Botao>
		{/snippet}
	</PageHeader>

	{#if falhou}
		<Aviso>Não foi possível carregar os arquivos. Recarregue a página.</Aviso>
	{:else if avisos}
		{@render avisos(m.temPronto)}
	{/if}

	<Card class="max-sm:p-4">
		<div class="flex flex-col gap-4">
			<AreaEnvio bind:tipo onselecionar={enviar} />
			{#if destino !== 'tutor'}
				<div class="flex flex-col gap-3 sm:flex-row sm:gap-8">
					<CaixaMarcacao id="{uid}-tutor" bind:checked={ligarAoTutor}>
						Ligar ao tutor
						<span class="block text-xs text-ink-2">
							{destino === 'listas'
								? 'O aivo lê a lista e ajuda o aluno questão por questão.'
								: 'O tutor também usa o arquivo nas respostas.'}
						</span>
					</CaixaMarcacao>
					{#if destino === 'provas_antigas'}
						<CaixaMarcacao id="{uid}-visivel" bind:checked={provaVisivel}>
							Mostrar aos alunos
							<span class="block text-xs text-ink-2">Sem marcar, só você vê a prova.</span>
						</CaixaMarcacao>
					{/if}
				</div>
			{/if}
		</div>
	</Card>

	{#if m.envios.length}
		<ListCard titulo="Enviando" subtitulo="Não feche a página até terminar.">
			{#each m.envios as envio (envio.chave)}
				<ItemEnvio {envio} ondescartar={m.descartarEnvio} onusarexistente={m.usarExistente} />
			{/each}
		</ListCard>
	{/if}

	{#if m.doDestino.length}
		<ListCard
			titulo={rotulo}
			subtitulo={m.emProcessamento ? 'Atualizando o status automaticamente…' : null}
		>
			{#each m.doDestino as material (material.id)}
				<ItemMaterial
					{material}
					atual={destino}
					onconfigurar={(alvo: Material) => (configurando = alvo)}
					onremover={m.pedirRemocao}
				/>
			{/each}
		</ListCard>
	{:else if !falhou && !m.envios.length}
		<EstadoVazio titulo="Nada aqui ainda" descricao={vazio} />
	{/if}
</div>

<ModalRemoverMaterial
	material={m.paraRemover}
	removendo={m.removendo}
	onconfirmar={m.confirmarRemocao}
	oncancelar={m.cancelarRemocao}
/>

<ModalDestinosMaterial
	material={configurando}
	salvando={salvandoDestinos}
	onsalvar={salvarDestinos}
	oncancelar={() => (configurando = null)}
/>

<ModalAdicionarDoAcervo
	bind:aberto={trazendo}
	materiais={m.foraDoDestino}
	{destino}
	rotuloDestino={rotulo}
	onconfirmar={m.trazerParaEstaAba}
/>
