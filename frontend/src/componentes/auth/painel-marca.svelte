<script lang="ts">
	import simbolo from '#lib/assets/brand/aivo-simbolo.svg';
	import MarcaAivo from './marca-aivo.svelte';

	/**
	 * Painel de boas-vindas das telas de acesso (login, convite, recuperar senha).
	 * Sempre no visual da identidade original: a classe `dark` faz os tokens do
	 * tema escuro valerem aqui dentro, mesmo com a página no tema claro.
	 * Gradiente de marca e ✦ são permitidos no login (DESIGN.md, seções 1 e 7).
	 */
	let { class: classe = '' }: { class?: string } = $props();
</script>

<aside
	class={[
		'dark relative flex flex-col justify-between overflow-hidden rounded-card border border-line bg-card p-8 xl:p-10',
		classe
	]}
>
	<!-- Brilho do gradiente de marca, atrás do símbolo -->
	<div
		aria-hidden="true"
		class="bg-brand-gradient pointer-events-none absolute -right-24 -bottom-28 size-[420px] rounded-full opacity-35 blur-3xl"
	></div>
	<span aria-hidden="true" class="absolute top-24 right-16 text-2xl text-chart-3 opacity-40">
		✦
	</span>
	<span aria-hidden="true" class="absolute top-44 right-36 text-sm text-chart-3 opacity-30">✦</span>
	<span aria-hidden="true" class="absolute bottom-40 left-10 text-lg text-chart-3 opacity-30">
		✦
	</span>

	<MarcaAivo tamanho={34} />

	<div class="relative">
		<img src={simbolo} alt="" aria-hidden="true" width="148" height="110" class="mb-8 opacity-95" />
		<h2
			class="font-display text-[40px] leading-[1.05] font-bold tracking-[-0.02em] text-ink xl:text-[48px]"
		>
			Aprender com quem <span class="text-accent">entende.</span>
		</h2>
		<p class="mt-4 max-w-sm text-[15px] text-ink-2">
			Seu tutor de IA, com o conteúdo do seu professor e a fonte de cada resposta.
		</p>
	</div>
</aside>
