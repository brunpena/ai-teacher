<script lang="ts" module>
	/** Ação principal do rodapé padrão: um botão comum (`onclick`) ou o envio de um formulário (`form`). */
	export interface AcaoModal {
		rotulo: string;
		onclick?: () => void;
		/** Id do `<form>` dentro do modal: o botão vira `type="submit"` dele. */
		form?: string;
		carregando?: boolean;
		desabilitado?: boolean;
		variante?: 'primario' | 'perigo';
	}
</script>

<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import type { Snippet } from 'svelte';
	import Botao from './botao.svelte';
	import BotaoIcone from './botao-icone.svelte';

	/**
	 * Modal sobre o `<dialog>` nativo: foco preso dentro dele, Esc fecha, o foco volta ao
	 * elemento que abriu e o fundo fica inerte. Clique no fundo escurecido também fecha.
	 * No mobile vira uma folha que sobe de baixo (docs/design/MOBILE.md, seção 5). Use `bind:aberto`.
	 * Com `acao`, o rodapé padrão é "Cancelar" + a ação; `rodape` substitui esse rodapé inteiro.
	 */
	let {
		aberto = $bindable(false),
		titulo,
		descricao = null,
		onfechar = undefined,
		acao = undefined,
		rotuloCancelar = 'Cancelar',
		class: classe = '',
		children,
		rodape
	}: {
		aberto?: boolean;
		titulo: string;
		descricao?: string | null;
		onfechar?: () => void;
		acao?: AcaoModal;
		rotuloCancelar?: string;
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
	class={cn(
		'folha-mobile m-auto w-[calc(100%-2rem)] max-w-lg overflow-y-auto overscroll-contain rounded-card border border-line bg-card-raised p-0 text-ink shadow-card-hover',
		'max-md:mx-0 max-md:mb-0 max-md:max-h-[90dvh] max-md:w-full max-md:max-w-none max-md:rounded-b-none max-md:border-b-0',
		'backdrop:bg-ink/40 backdrop:backdrop-blur-[2px]',
		classe
	)}
>
	<div
		class="flex flex-col gap-5 p-6 max-md:pt-3 max-md:pb-[calc(env(safe-area-inset-bottom)+1.5rem)]"
	>
		<span aria-hidden="true" class="mx-auto h-1 w-9 rounded-full bg-line md:hidden"></span>
		<header class="flex items-start justify-between gap-4">
			<div class="min-w-0">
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
		{#if rodape || acao}
			<!-- no mobile as ações empilham em largura total, com a principal (a última) em cima -->
			<footer class="flex flex-wrap justify-end gap-2 max-md:flex-col-reverse max-md:*:w-full">
				{#if rodape}
					{@render rodape()}
				{:else if acao}
					<Botao variante="ghost" disabled={acao.carregando} onclick={() => dialogo?.close()}>
						{rotuloCancelar}
					</Botao>
					<Botao
						type={acao.form ? 'submit' : 'button'}
						form={acao.form}
						variante={acao.variante ?? 'primario'}
						carregando={acao.carregando}
						disabled={acao.desabilitado}
						onclick={acao.onclick}
					>
						{acao.rotulo}
					</Botao>
				{/if}
			</footer>
		{/if}
	</div>
</dialog>
