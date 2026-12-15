<script lang="ts">
	import type { Snippet } from 'svelte';
	import { AlternarTema } from '#componentes/ui/index.ts';
	import MarcaAivo from './marca-aivo.svelte';
	import PainelMarca from './painel-marca.svelte';

	/**
	 * Moldura das telas de acesso (login, entrar com código, convite, recuperar senha,
	 * verificar e-mail). Do `lg` para cima: painel de marca à esquerda e o card à direita,
	 * dentro da moldura `surface`. Abaixo do `md` (MOBILE.md): sem moldura, tela cheia no
	 * `canvas`, coluna centralizada, safe areas respeitadas e só a marca no topo no lugar
	 * do painel. O card rola com a página, então o teclado não esconde o botão de enviar.
	 */
	let {
		largura = 'estreita',
		exemplo = false,
		rodape,
		children
	}: {
		/** `larga` para formulários com campos lado a lado (entrar com código). */
		largura?: 'estreita' | 'larga';
		/** Só na rota `/design`: vira `<div>` e não ocupa a tela inteira. */
		exemplo?: boolean;
		rodape?: Snippet;
		children: Snippet;
	} = $props();
</script>

<svelte:element
	this={exemplo ? 'div' : 'main'}
	class={['bg-canvas md:p-4', !exemplo && 'min-h-dvh']}
>
	<div
		class={[
			'grid md:gap-4',
			!exemplo && 'min-h-dvh md:min-h-[calc(100dvh-2rem)]',
			'md:rounded-shell md:border md:border-line md:bg-surface md:p-4 lg:grid-cols-[1.05fr_1fr]'
		]}
	>
		<PainelMarca class="hidden lg:flex" />

		<section
			class="flex min-w-0 flex-col pt-[calc(env(safe-area-inset-top)+0.75rem)] pr-[max(1rem,env(safe-area-inset-right))] pb-[calc(env(safe-area-inset-bottom)+1rem)] pl-[max(1rem,env(safe-area-inset-left))] min-[400px]:pr-[max(1.25rem,env(safe-area-inset-right))] min-[400px]:pl-[max(1.25rem,env(safe-area-inset-left))] md:px-6 md:py-3"
		>
			<header class="flex min-h-11 items-center justify-between gap-4">
				<!-- No lg o painel já mostra a marca; aqui ela some sem mudar a altura do cabeçalho -->
				<MarcaAivo tamanho={30} class="lg:invisible" />
				<AlternarTema />
			</header>

			<div class="flex flex-1 items-center justify-center py-6 md:py-10">
				<div
					class={[
						'w-full min-w-0 rounded-card border border-line bg-card p-5 shadow-card min-[400px]:p-6 sm:p-8',
						largura === 'larga' ? 'max-w-[460px]' : 'max-w-[420px]'
					]}
				>
					{@render children()}
				</div>
			</div>

			{#if rodape}
				<div class="mx-auto max-w-[420px] text-center text-xs text-ink-3">
					{@render rodape()}
				</div>
			{/if}
		</section>
	</div>
</svelte:element>
