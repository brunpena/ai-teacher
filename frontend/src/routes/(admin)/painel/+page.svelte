<script lang="ts">
	import BotaoSair from '#componentes/auth/botao-sair.svelte';
	import { AlternarTema, EmConstrucao } from '#componentes/ui/index.ts';
</script>

<EmConstrucao titulo="Painel da escola" descricao="Membros, disciplinas e estatísticas da escola.">
	{#snippet acoes()}
		<AlternarTema />
		<BotaoSair />
	{/snippet}
</EmConstrucao>
