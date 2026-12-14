<script lang="ts">
	import type { Snippet } from 'svelte';
	import BotaoIcone from '#componentes/ui/botao-icone.svelte';

	/**
	 * Gaveta lateral do mobile para a lista de conversas (UC-21). Usa o `<dialog>` nativo:
	 * foco preso, Esc fecha e o fundo fica inerte. Clique no fundo também fecha.
	 */
	let {
		aberta = $bindable(false),
		titulo = 'Conversas',
		children
	}: { aberta?: boolean; titulo?: string; children: Snippet } = $props();

	let dialogo = $state<HTMLDialogElement>();
	const uid = $props.id();

	$effect(() => {
		if (!dialogo) return;
		if (aberta && !dialogo.open) dialogo.showModal();
		else if (!aberta && dialogo.open) dialogo.close();
	});

	function cliqueNoFundo(evento: MouseEvent) {
		if (evento.target === dialogo) dialogo?.close();
	}
</script>

<!-- O Esc e o foco preso são do <dialog>; o clique no fundo é um atalho a mais. -->
<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_noninteractive_element_interactions -->
<dialog
	bind:this={dialogo}
	onclose={() => (aberta = false)}
	onclick={cliqueNoFundo}
	aria-labelledby="{uid}-titulo"
	class="m-0 h-dvh max-h-dvh w-[min(20rem,calc(100%-3rem))] max-w-none rounded-r-card border-r border-line bg-card-raised p-0 text-ink shadow-card-hover backdrop:bg-ink/40 backdrop:backdrop-blur-[2px]"
>
	<div class="flex h-full flex-col gap-4 p-5">
		<header class="flex items-center justify-between gap-3">
			<h2 id="{uid}-titulo" class="font-display text-lg font-bold tracking-[-0.01em]">
				{titulo}
			</h2>
			<BotaoIcone icone="fechar" rotulo="Fechar" onclick={() => dialogo?.close()} />
		</header>
		{@render children()}
	</div>
</dialog>
