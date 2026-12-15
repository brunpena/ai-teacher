<script lang="ts">
	import { Botao, Icone, Selecao } from '#componentes/ui/index.ts';
	import { EXTENSOES_ACEITAS, TIPOS_MATERIAL } from '#lib/materiais.ts';
	import ModalColarTexto from './modal-colar-texto.svelte';
	import type { TipoMaterial } from '#tipos/materiais.ts';

	/** Área de envio (UC-13): arrastar e soltar, escolher no botão ou colar um texto, com o tipo do material. */
	let {
		tipo = $bindable('slide'),
		desabilitado = false,
		onselecionar
	}: {
		tipo?: TipoMaterial;
		desabilitado?: boolean;
		onselecionar: (arquivos: File[], tipo: TipoMaterial) => void;
	} = $props();

	let arrastando = $state(false);
	let colandoTexto = $state(false);
	let entrada = $state<HTMLInputElement>();
	const uid = $props.id();

	function entregar(lista: FileList | null) {
		const arquivos = lista ? Array.from(lista) : [];
		if (arquivos.length) onselecionar(arquivos, tipo);
		if (entrada) entrada.value = '';
	}

	function aoSoltar(evento: DragEvent) {
		evento.preventDefault();
		arrastando = false;
		if (!desabilitado) entregar(evento.dataTransfer?.files ?? null);
	}
</script>

<div class="flex flex-col gap-3">
	<Selecao id="{uid}-tipo" rotulo="Tipo do material" bind:value={tipo} class="sm:max-w-xs">
		{#each TIPOS_MATERIAL as t (t.valor)}
			<option value={t.valor}>{t.rotulo}</option>
		{/each}
	</Selecao>

	<!-- svelte-ignore a11y_no_static_element_interactions -->
	<div
		ondragover={(e) => {
			e.preventDefault();
			if (!desabilitado) arrastando = true;
		}}
		ondragleave={() => (arrastando = false)}
		ondrop={aoSoltar}
		class={[
			'flex flex-col items-center gap-3 rounded-card border-2 border-dashed p-8 text-center transition-colors duration-150 ease-out',
			arrastando ? 'border-primary bg-primary-soft' : 'border-line bg-muted/40'
		]}
	>
		<span
			class="grid size-12 place-items-center rounded-tile bg-primary-soft text-primary-soft-ink"
		>
			<Icone nome="upload" tamanho={22} />
		</span>
		<div>
			<p class="text-[15px] font-semibold text-ink">Arraste os arquivos aqui</p>
			<p class="mt-1 text-sm text-ink-2">
				ou escolha no computador: PDF, TXT ou Markdown. Também dá para colar o texto direto.
			</p>
		</div>
		<input
			bind:this={entrada}
			type="file"
			multiple
			accept={EXTENSOES_ACEITAS}
			class="sr-only"
			tabindex="-1"
			aria-hidden="true"
			onchange={(e) => entregar(e.currentTarget.files)}
		/>
		<div class="flex flex-wrap justify-center gap-2">
			<Botao variante="secundario" disabled={desabilitado} onclick={() => entrada?.click()}>
				Escolher arquivos
			</Botao>
			<Botao variante="ghost" disabled={desabilitado} onclick={() => (colandoTexto = true)}>
				<Icone nome="documento" tamanho={18} />
				Colar texto
			</Botao>
		</div>
	</div>
</div>

<ModalColarTexto
	bind:aberto={colandoTexto}
	onconfirmar={(arquivo) => onselecionar([arquivo], tipo)}
/>
