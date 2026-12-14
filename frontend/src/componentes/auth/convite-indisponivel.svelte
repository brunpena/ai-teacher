<script lang="ts">
	import { Botao } from '#componentes/ui/index.ts';

	/**
	 * Estado de erro da tela de convite (inválido, vencido ou já usado). Sempre mostra o
	 * próximo passo: pedir um convite novo à escola ou ir para o login. O motivo exibido
	 * não revela nada além do que o próprio link já diz.
	 */
	let { titulo, descricao }: { titulo: string; descricao: string } = $props();
</script>

<div class="relative flex flex-col items-start">
	<span
		aria-hidden="true"
		class="grid size-12 place-items-center rounded-tile bg-lavender-soft text-xl text-primary-soft-ink"
	>
		✦
	</span>
	<h1
		class="mt-4 font-display text-[30px] leading-tight font-bold tracking-[-0.02em] text-ink sm:text-[32px]"
	>
		{titulo}
	</h1>
	<p class="mt-2 text-sm text-ink-2">{descricao}</p>
	<p class="mt-3 text-sm text-ink-2">
		Peça um convite novo ao administrador da sua escola. Se você já tem conta, é só entrar.
	</p>
	<Botao href="/login" variante="primario" seta class="mt-7">Ir para o login</Botao>
</div>
