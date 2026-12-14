<script lang="ts">
	import { Botao, Icone } from '#componentes/ui/index.ts';
	import { TIPOS_MATERIAL } from '#lib/materiais.ts';
	import type { TipoMaterial } from '#tipos/materiais.ts';

	/** Área de envio (UC-13): arrastar e soltar ou escolher no botão, com o tipo do material. */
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
	<div class="flex flex-col gap-1.5 sm:max-w-xs">
		<label for="{uid}-tipo" class="text-sm font-medium text-ink">Tipo do material</label>
		<select
			id="{uid}-tipo"
			bind:value={tipo}
			class="h-11 rounded-tile border border-line bg-muted px-3 text-sm text-ink focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none"
		>
			{#each TIPOS_MATERIAL as t (t.valor)}
				<option value={t.valor}>{t.rotulo}</option>
			{/each}
		</select>
	</div>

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
				ou escolha no computador. Os limites de tamanho e formato são conferidos no envio.
			</p>
		</div>
		<input
			bind:this={entrada}
			type="file"
			multiple
			class="sr-only"
			tabindex="-1"
			aria-hidden="true"
			onchange={(e) => entregar(e.currentTarget.files)}
		/>
		<Botao variante="secundario" disabled={desabilitado} onclick={() => entrada?.click()}>
			Escolher arquivos
		</Botao>
	</div>
</div>
