<script lang="ts">
	import BotaoSair from '#componentes/auth/botao-sair.svelte';
	import { AlternarTema, EmConstrucao } from '#componentes/ui/index.ts';
</script>

<EmConstrucao titulo="Minhas disciplinas" descricao="As disciplinas em que você está matriculado.">
	{#snippet acoes()}
		<AlternarTema />
		<BotaoSair />
	{/snippet}
</EmConstrucao>
