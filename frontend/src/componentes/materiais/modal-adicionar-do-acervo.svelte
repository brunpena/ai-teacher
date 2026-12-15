<script lang="ts">
	import { Botao, CaixaMarcacao, EstadoVazio, Modal } from '#componentes/ui/index.ts';
	import { ROTULO_TIPO } from '#lib/materiais.ts';
	import type { Destino, Material } from '#tipos/materiais.ts';
	import DestinosMaterial from './destinos-material.svelte';

	/**
	 * Traz para a aba aberta arquivos que já estão no acervo da disciplina (UC-25), sem enviar
	 * de novo. Ex.: ligar ao tutor uma lista já publicada, ou publicar uma prova antiga.
	 */
	let {
		aberto = $bindable(false),
		materiais,
		destino,
		rotuloDestino,
		onconfirmar
	}: {
		aberto?: boolean;
		materiais: Material[];
		destino: Destino;
		rotuloDestino: string;
		onconfirmar: (ids: string[]) => Promise<void>;
	} = $props();

	const uid = $props.id();
	let marcados = $state<Record<string, boolean>>({});
	let salvando = $state(false);
	const escolhidos = $derived(Object.keys(marcados).filter((id) => marcados[id]));

	function limpar() {
		marcados = {};
	}

	async function confirmar(evento: SubmitEvent) {
		evento.preventDefault();
		if (!escolhidos.length) return;
		salvando = true;
		try {
			await onconfirmar(escolhidos);
			limpar();
			aberto = false;
		} finally {
			salvando = false;
		}
	}
</script>

<Modal
	bind:aberto
	titulo="Adicionar do acervo"
	descricao="Arquivos que você já enviou para outras abas. Eles passam a aparecer em {rotuloDestino}."
	onfechar={limpar}
	class="sm:max-w-xl"
>
	{#if materiais.length}
		<form id="{uid}-form" onsubmit={confirmar} novalidate>
			<fieldset>
				<legend class="sr-only">Arquivos do acervo</legend>
				<ul class="divide-y divide-line">
					{#each materiais as material (material.id)}
						<li class="py-3">
							<!-- Função no bind: o item ainda não marcado vale false, nunca undefined -->
							<CaixaMarcacao
								id="{uid}-{material.id}"
								bind:checked={
									() => marcados[material.id] ?? false, (v) => (marcados[material.id] = v)
								}
							>
								<span class="font-medium">{material.titulo}</span>
								<span class="mt-1 flex flex-wrap items-center gap-2 text-xs text-ink-2">
									{ROTULO_TIPO[material.tipo]}
									<DestinosMaterial {material} atual={destino} />
								</span>
							</CaixaMarcacao>
						</li>
					{/each}
				</ul>
			</fieldset>
		</form>
	{:else}
		<EstadoVazio
			titulo="Nada para trazer"
			descricao="Todos os arquivos do acervo já aparecem nesta aba."
		/>
	{/if}
	{#snippet rodape()}
		<Botao variante="ghost" onclick={() => (aberto = false)}>Cancelar</Botao>
		{#if materiais.length}
			<Botao type="submit" form="{uid}-form" carregando={salvando} disabled={!escolhidos.length}>
				Adicionar {escolhidos.length ? `(${escolhidos.length})` : ''}
			</Botao>
		{/if}
	{/snippet}
</Modal>
