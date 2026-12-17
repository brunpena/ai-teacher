<script lang="ts">
	import type { Snippet } from 'svelte';
	import { page } from '$app/state';
	import { vincularUsuario } from '#lib/cache-sessao.ts';
	import type { ItemNavegacao } from '#lib/navegacao.ts';
	import { ConteinerToasts } from '#componentes/ui/index.ts';
	import BarraSuperiorMobile from './barra-superior-mobile.svelte';
	import GavetaNavegacao from './gaveta-navegacao.svelte';
	import IconRail from './icon-rail.svelte';

	/**
	 * Casca do app logado.
	 * - Do `md` para cima (DESIGN.md, seção 7): `canvas` ao fundo e uma moldura `surface` de 32px
	 *   com o IconRail e o conteúdo.
	 * - No mobile (docs/design/MOBILE.md): tela cheia, sem moldura, conteúdo numa coluna
	 *   centralizada, barra superior flutuante com a bolinha do menu e a gaveta lateral.
	 * Também monta o container de toasts.
	 */
	let { itens, children }: { itens: ItemNavegacao[]; children: Snippet } = $props();

	const idGaveta = $props.id();

	// O cache de leituras é de um usuário só: se quem está logado mudar, ele começa vazio
	$effect.pre(() => {
		vincularUsuario((page.data.sessao as { usuarioId?: string } | undefined)?.usuarioId ?? null);
	});
</script>

<BarraSuperiorMobile {idGaveta} />

<div class="min-h-dvh bg-canvas md:p-4 [@media(max-height:560px)]:md:p-2">
	<div
		class="flex min-h-dvh gap-4 md:min-h-[calc(100dvh-2rem)] md:rounded-shell md:border md:border-line md:bg-surface md:p-4 [@media(max-height:560px)]:md:min-h-[calc(100dvh-1rem)] [@media(max-height:560px)]:md:p-2"
	>
		<IconRail {itens} />
		<main
			class="mx-auto flex w-full max-w-[680px] min-w-0 flex-1 flex-col gap-3 px-4 pt-[calc(env(safe-area-inset-top)+4.5rem)] pb-[calc(env(safe-area-inset-bottom)+2rem)] min-[400px]:px-5 md:mx-0 md:max-w-none md:gap-6 md:p-4"
		>
			{@render children()}
		</main>
	</div>
</div>

<GavetaNavegacao {itens} id={idGaveta} />

<ConteinerToasts />
