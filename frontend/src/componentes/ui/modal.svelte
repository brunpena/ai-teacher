<script lang="ts">
	import type { Snippet } from 'svelte';
	import BotaoIcone from './botao-icone.svelte';

	/**
	 * Modal sobre o `<dialog>` nativo: foco preso dentro dele, Esc fecha, o foco volta ao
	 * elemento que abriu e o fundo fica inerte. Clique no fundo escurecido também fecha.
	 * Use `bind:aberto`.
	 */
	let {
		aberto = $bindable(false),
		titulo,
		descricao = null,
		onfechar = undefined,
		class: classe = '',
		children,
		rodape
	}: {
		aberto?: boolean;
		titulo: string;
		descricao?: string | null;
		onfechar?: () => void;
		class?: string;
		children?: Snippet;
		rodape?: Snippet;
	} = $props();

	let dialogo = $state<HTMLDialogElement>();
	const uid = $props.id();

	$effect(() => {
		if (!dialogo) return;
		if (aberto && !dialogo.open) dialogo.showModal();
		else if (!aberto && dialogo.open) dialogo.close();
	});

	function aoFechar() {
		aberto = false;
		onfechar?.();
	}

	function cliqueNoFundo(evento: MouseEvent) {
		if (evento.target === dialogo) dialogo?.close();
	}
</script>

<!-- O Esc e o foco preso são do <dialog>; o clique no fundo é um atalho a mais, não o único caminho. -->
<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_noninteractive_element_interactions -->
<dialog
	bind:this={dialogo}
	onclose={aoFechar}
	onclick={cliqueNoFundo}
	aria-labelledby="{uid}-titulo"
	aria-describedby={descricao ? `${uid}-descricao` : undefined}
	class={[
		'm-auto w-[calc(100%-2rem)] max-w-lg rounded-card border border-line bg-card-raised p-0 text-ink shadow-card-hover',
		'backdrop:bg-ink/40 backdrop:backdrop-blur-[2px]',
		classe
	]}
>
	<div class="flex flex-col gap-5 p-6">
		<header class="flex items-start justify-between gap-4">
			<div>
				<h2 id="{uid}-titulo" class="font-display text-xl font-bold tracking-[-0.02em] text-ink">
					{titulo}
				</h2>
				{#if descricao}
					<p id="{uid}-descricao" class="mt-1 text-sm text-ink-2">{descricao}</p>
				{/if}
			</div>
			<BotaoIcone icone="fechar" rotulo="Fechar" onclick={() => dialogo?.close()} />
		</header>
		{#if children}
			<div>{@render children()}</div>
		{/if}
		{#if rodape}
			<footer class="flex flex-wrap justify-end gap-2">{@render rodape()}</footer>
		{/if}
	</div>
</dialog>
