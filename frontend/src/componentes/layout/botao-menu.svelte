<script lang="ts">
	import { Icone } from '#componentes/ui/index.ts';

	/**
	 * A "bolinha" do mobile (docs/design/MOBILE.md, seção 2.1): círculo de 44px no canto superior
	 * esquerdo, único ponto de entrada da navegação. Abre a gaveta lateral.
	 */
	let {
		aberta = false,
		controla,
		onclick
	}: { aberta?: boolean; controla?: string; onclick: () => void } = $props();
</script>

<button
	type="button"
	{onclick}
	aria-label="Abrir menu"
	aria-expanded={aberta}
	aria-controls={controla}
	class="grid size-11 shrink-0 place-items-center rounded-full border border-line bg-card text-ink shadow-card transition-colors duration-150 ease-out hover:bg-muted focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-canvas focus-visible:outline-none"
>
	<Icone nome="menu" tamanho={20} />
</button>
