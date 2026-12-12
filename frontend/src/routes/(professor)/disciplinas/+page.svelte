<script lang="ts">
	import BotaoSair from '#componentes/auth/botao-sair.svelte';
	import { AlternarTema, EmConstrucao } from '#componentes/ui/index.ts';
</script>

<EmConstrucao titulo="Disciplinas" descricao="As disciplinas em que você dá aula.">
	{#snippet acoes()}
		<AlternarTema />
		<BotaoSair />
	{/snippet}
</EmConstrucao>
