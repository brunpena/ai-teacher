<script lang="ts">
	import type { Snippet } from 'svelte';
	import Botao from './botao.svelte';
	import Modal from './modal.svelte';

	/**
	 * Confirmação de uma ação que apaga, remove ou desativa (DESIGN.md, seção 7): "Cancelar" em
	 * ghost e a confirmação final em `perigo`. O botão que abre este modal continua secundário.
	 * Enquanto `carregando`, o Cancelar fica desabilitado para a ação não ficar pela metade.
	 * `children` é o texto extra abaixo da descrição (o que acontece depois, se dá para desfazer).
	 */
	let {
		aberto = $bindable(false),
		titulo,
		descricao = null,
		rotuloConfirmar,
		carregando = false,
		onconfirmar,
		onfechar = undefined,
		children
	}: {
		aberto?: boolean;
		titulo: string;
		descricao?: string | null;
		rotuloConfirmar: string;
		carregando?: boolean;
		onconfirmar: () => void;
		onfechar?: () => void;
		children?: Snippet;
	} = $props();
</script>

<Modal bind:aberto {titulo} {descricao} {onfechar}>
	{#if children}
		<div class="text-sm text-ink-2">{@render children()}</div>
	{/if}
	{#snippet rodape()}
		<Botao variante="ghost" disabled={carregando} onclick={() => (aberto = false)}>Cancelar</Botao>
		<Botao variante="perigo" {carregando} onclick={onconfirmar}>{rotuloConfirmar}</Botao>
	{/snippet}
</Modal>
