<script lang="ts">
	import BotaoSair from '#componentes/auth/botao-sair.svelte';
	import { AlternarTema, EmConstrucao } from '#componentes/ui/index.ts';
</script>

<EmConstrucao titulo="Escolas" descricao="Escolas da plataforma, planos e limites.">
	{#snippet acoes()}
		<AlternarTema />
		<BotaoSair />
	{/snippet}
</EmConstrucao>
