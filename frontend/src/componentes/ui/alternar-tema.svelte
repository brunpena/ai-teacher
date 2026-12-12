<script lang="ts">
	import { storeTema } from '#store/store-tema.svelte.ts';
	import BotaoIcone from './botao-icone.svelte';

	// Botão circular do PageHeader que troca entre tema claro e escuro (DESIGN.md, seção 7).
	let { class: classe = '' }: { class?: string } = $props();
</script>

<BotaoIcone
	icone={storeTema.atual === 'escuro' ? 'sol' : 'lua'}
	rotulo={storeTema.atual === 'escuro' ? 'Usar tema claro' : 'Usar tema escuro'}
	onclick={() => storeTema.alternar()}
	class={classe}
/>
