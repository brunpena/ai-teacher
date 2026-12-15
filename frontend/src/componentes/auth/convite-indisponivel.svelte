<script lang="ts">
	import { Botao } from '#componentes/ui/index.ts';
	import CabecalhoAcesso from './cabecalho-acesso.svelte';

	/**
	 * Estado de erro da tela de convite (inválido, vencido ou já usado). Sempre mostra o
	 * próximo passo: pedir um convite novo à escola ou ir para o login. O motivo exibido
	 * não revela nada além do que o próprio link já diz.
	 */
	let { titulo, descricao }: { titulo: string; descricao: string } = $props();
</script>

<CabecalhoAcesso {titulo} icone="marca">
	<p>{descricao}</p>
	<p class="mt-3">
		Peça um convite novo ao administrador da sua escola. Se você já tem conta, é só entrar.
	</p>
</CabecalhoAcesso>
<Botao href="/login" variante="primario" seta larguraTotal>Ir para o login</Botao>
