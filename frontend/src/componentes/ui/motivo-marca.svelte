<script lang="ts">
	import Icone from './icone.svelte';

	/**
	 * Motivo ✦ de fundo (DESIGN.md, seção 7): dois sparkles `chart-3` a 30–40%, um no canto de
	 * cima à esquerda e outro embaixo à direita. Só em estados vazios, onboarding e card de
	 * destaque. O pai precisa de `relative overflow-hidden`; o conteúdo dele fica por cima.
	 */
</script>

<Icone
	nome="marca"
	tamanho={26}
	class="pointer-events-none absolute top-6 left-8 text-chart-3 opacity-40"
/>
<Icone
	nome="marca"
	tamanho={40}
	class="pointer-events-none absolute right-10 bottom-8 text-chart-3 opacity-30"
/>
