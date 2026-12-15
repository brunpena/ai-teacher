<script lang="ts">
	import { Aviso, Botao, CaixaMarcacao, Modal } from '#componentes/ui/index.ts';
	import { DESTINOS, ORDEM_DESTINOS } from '#lib/materiais.ts';
	import type { Destinos, Material } from '#tipos/materiais.ts';

	/**
	 * "Onde aparece" (UC-25): liga e desliga os destinos de um arquivo do acervo. Ao menos um
	 * fica ligado (RN-21); para tirar de tudo, o professor remove o arquivo.
	 */
	let {
		material,
		salvando = false,
		onsalvar,
		oncancelar
	}: {
		material: Material | null;
		salvando?: boolean;
		onsalvar: (destinos: Destinos) => void;
		oncancelar: () => void;
	} = $props();

	const uid = $props.id();
	let aberto = $derived(material !== null);
	let escolha = $state<Destinos>({
		no_tutor: true,
		em_listas: false,
		em_acompanhamento: false,
		em_provas_antigas: false,
		prova_visivel_aluno: false
	});

	// Cada vez que abre, parte do que o arquivo tem hoje
	$effect.pre(() => {
		if (!material) return;
		escolha = {
			no_tutor: material.no_tutor,
			em_listas: material.em_listas,
			em_acompanhamento: material.em_acompanhamento,
			em_provas_antigas: material.em_provas_antigas,
			prova_visivel_aluno: material.prova_visivel_aluno
		};
	});

	const algumDestino = $derived(
		escolha.no_tutor || escolha.em_listas || escolha.em_acompanhamento || escolha.em_provas_antigas
	);
	const saiDoTutor = $derived(!!material?.no_tutor && !escolha.no_tutor);

	function salvar(evento: SubmitEvent) {
		evento.preventDefault();
		if (!algumDestino) return;
		onsalvar({
			...escolha,
			prova_visivel_aluno: escolha.em_provas_antigas && escolha.prova_visivel_aluno
		});
	}
</script>

<Modal
	bind:aberto
	titulo="Onde este arquivo aparece"
	descricao={material ? `"${material.titulo}"` : null}
	onfechar={oncancelar}
>
	<form id="{uid}-form" class="flex flex-col gap-4" onsubmit={salvar} novalidate>
		<fieldset class="flex flex-col gap-3">
			<legend class="sr-only">Destinos do arquivo</legend>
			{#each ORDEM_DESTINOS as destino (destino)}
				{@const info = DESTINOS[destino]}
				<CaixaMarcacao id="{uid}-{destino}" bind:checked={escolha[info.campo]}>
					<span class="font-medium">{info.rotulo}</span>
					<span class="block text-xs text-ink-2">{info.descricao}</span>
				</CaixaMarcacao>
				{#if destino === 'provas_antigas' && escolha.em_provas_antigas}
					<CaixaMarcacao
						id="{uid}-prova-visivel"
						bind:checked={escolha.prova_visivel_aluno}
						class="ml-8"
					>
						Mostrar aos alunos
						<span class="block text-xs text-ink-2">
							A prova aparece na aba "Provas antigas" do aluno.
						</span>
					</CaixaMarcacao>
				{/if}
			{/each}
		</fieldset>

		{#if !algumDestino}
			<Aviso tipo="info">
				Deixe o arquivo em pelo menos um lugar. Para tirar de tudo, remova o arquivo.
			</Aviso>
		{:else if saiDoTutor}
			<Aviso tipo="info">
				O tutor deixa de usar este arquivo nas respostas assim que você salvar.
			</Aviso>
		{/if}
	</form>
	{#snippet rodape()}
		<Botao variante="ghost" onclick={() => (aberto = false)}>Cancelar</Botao>
		<Botao type="submit" form="{uid}-form" carregando={salvando} disabled={!algumDestino}>
			Salvar
		</Botao>
	{/snippet}
</Modal>
