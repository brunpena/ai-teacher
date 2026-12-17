<script module lang="ts">
	// A cascata dos itens roda só na primeira abertura da sessão (MOBILE.md, seção 3.2)
	let jaAbriu = false;
</script>

<script lang="ts">
	import { untrack } from 'svelte';
	import { afterNavigate } from '$app/navigation';
	import { page } from '$app/state';
	import { MediaQuery } from 'svelte/reactivity';
	import simbolo from '#lib/assets/brand/aivo-simbolo.svg';
	import { limparCache } from '#lib/cache-sessao.ts';
	import { ITEM_CONTA, itemAtivo, type ItemNavegacao } from '#lib/navegacao.ts';
	import { AlternarTema, BotaoIcone, Icone } from '#componentes/ui/index.ts';
	import { storeNavegacaoMobile as nav } from '#store/store-navegacao-mobile.svelte.ts';

	/**
	 * Gaveta lateral do mobile (docs/design/MOBILE.md, seção 3): reúne os itens do papel, a seção
	 * emprestada pela página (ex.: conversas do chat) e, no rodapé, conta, tema e sair.
	 * Usa o `<dialog>` nativo (foco preso, Esc e voltar do Android fecham, fundo inerte), entra
	 * deslizando pela esquerda e fecha arrastando para a esquerda ou tocando no fundo.
	 */
	let { itens, id }: { itens: ItemNavegacao[]; id: string } = $props();

	let dialogo = $state<HTMLDialogElement>();
	let fechando = $state(false);
	let cascata = $state(false);
	/** Deslocamento do arrasto em px (≤ 0). */
	let arrasto = $state(0);
	let arrastando = $state(false);
	let toqueInicio = { x: 0, y: 0, t: 0, horizontal: null as boolean | null };

	const desktop = new MediaQuery('min-width: 768px');

	$effect(() => {
		if (!dialogo) return;
		if (nav.gavetaAberta && !dialogo.open) {
			cascata = !jaAbriu;
			jaAbriu = true;
			fechando = false;
			arrasto = 0;
			dialogo.showModal();
		} else if (nav.gavetaAberta && dialogo.open && untrack(() => fechando)) {
			// Reaberta no meio da animação de fechar: cancela o fechamento
			fechando = false;
		} else if (!nav.gavetaAberta && dialogo.open) {
			fechando = true;
			// Garantia caso o animationend não chegue (aba em segundo plano, por exemplo)
			const alvo = dialogo;
			const reserva = setTimeout(() => alvo.open && alvo.close(), 400);
			return () => clearTimeout(reserva);
		}
	});

	// No desktop a navegação é o IconRail: a gaveta não fica aberta por trás
	$effect(() => {
		if (desktop.current) nav.fechar();
	});

	afterNavigate(() => nav.fechar());

	function aoTerminarAnimacao(evento: AnimationEvent) {
		if (evento.animationName === 'gaveta-sair' && dialogo?.open) dialogo.close();
	}

	function aoFechar() {
		fechando = false;
		arrasto = 0;
		nav.fechar();
	}

	function aoCancelar(evento: Event) {
		// Esc e o voltar do Android: fecha com a animação
		evento.preventDefault();
		nav.fechar();
	}

	function cliqueNoFundo(evento: MouseEvent) {
		if (evento.target === dialogo) nav.fechar();
	}

	function aoTocar(evento: TouchEvent) {
		const toque = evento.touches[0];
		toqueInicio = { x: toque.clientX, y: toque.clientY, t: evento.timeStamp, horizontal: null };
	}

	function aoArrastar(evento: TouchEvent) {
		const toque = evento.touches[0];
		const dx = toque.clientX - toqueInicio.x;
		const dy = toque.clientY - toqueInicio.y;
		// Decide a direção no primeiro movimento: rolagem vertical da lista não arrasta a gaveta
		if (toqueInicio.horizontal === null && Math.abs(dx) + Math.abs(dy) > 8) {
			toqueInicio.horizontal = Math.abs(dx) > Math.abs(dy);
		}
		if (!toqueInicio.horizontal) return;
		arrastando = true;
		arrasto = Math.min(0, dx);
	}

	function aoSoltar(evento: TouchEvent) {
		if (!arrastando) return;
		arrastando = false;
		const largura = dialogo?.offsetWidth ?? 320;
		const velocidade = arrasto / Math.max(1, evento.timeStamp - toqueInicio.t);
		if (arrasto < -largura * 0.4 || velocidade < -0.5) nav.fechar();
		else arrasto = 0;
	}

	// Arrastar a partir da borda esquerda abre a gaveta
	let bordaInicio: { x: number; y: number } | null = null;

	function bordaTocar(evento: TouchEvent) {
		const toque = evento.touches[0];
		bordaInicio =
			!desktop.current && !nav.gavetaAberta && toque.clientX <= 20
				? { x: toque.clientX, y: toque.clientY }
				: null;
	}

	function bordaArrastar(evento: TouchEvent) {
		if (!bordaInicio) return;
		const toque = evento.touches[0];
		const dx = toque.clientX - bordaInicio.x;
		if (Math.abs(toque.clientY - bordaInicio.y) > dx) bordaInicio = null;
		else if (dx > 40) {
			bordaInicio = null;
			nav.abrir();
		}
	}

	const foco =
		'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none';
</script>

<svelte:window ontouchstart={bordaTocar} ontouchmove={bordaArrastar} />

<!-- O Esc e o foco preso são do <dialog>; o clique no fundo e o arrasto são atalhos a mais. -->
<dialog
	bind:this={dialogo}
	{id}
	aria-label="Menu"
	onclose={aoFechar}
	oncancel={aoCancelar}
	onclick={cliqueNoFundo}
	onanimationend={aoTerminarAnimacao}
	ontouchstart={aoTocar}
	ontouchmove={aoArrastar}
	ontouchend={aoSoltar}
	ontouchcancel={aoSoltar}
	style:transform={arrasto ? `translateX(${arrasto}px)` : undefined}
	class={[
		'gaveta m-0 h-dvh max-h-dvh w-[min(85vw,20rem)] max-w-none rounded-r-card border-r border-line bg-card-raised p-0 text-ink shadow-card-hover',
		'backdrop:bg-ink/40 backdrop:backdrop-blur-[2px]',
		fechando && 'fechando',
		!arrastando && !fechando && 'transition-transform duration-200 ease-out'
	]}
>
	<div
		class="flex h-full flex-col gap-4 px-4 pt-[calc(env(safe-area-inset-top)+1rem)] pb-[calc(env(safe-area-inset-bottom)+1rem)]"
	>
		<header class="flex items-center justify-between gap-3 px-1">
			<a href="/" class={['flex min-h-11 items-center gap-2.5 rounded-tile', foco]}>
				<span class="grid size-9 place-items-center rounded-tile bg-primary-soft">
					<img src={simbolo} alt="" width="22" height="22" />
				</span>
				<span class="font-display text-lg font-bold tracking-[-0.01em]">aivo</span>
			</a>
			<BotaoIcone icone="fechar" rotulo="Fechar menu" class="size-11" onclick={() => nav.fechar()} />
		</header>

		<nav aria-label="Navegação principal">
			<ul class="flex flex-col gap-1">
				{#each itens as item, i (item.href)}
					{@const ativo = itemAtivo(page.url.pathname, item.href)}
					<li class={[cascata && 'item-gaveta']} style:animation-delay="{i * 30}ms">
						<a
							href={item.href}
							aria-current={ativo ? 'page' : undefined}
							onclick={() => nav.fechar()}
							class={[
								'flex h-12 items-center gap-3 rounded-[14px] px-3 text-[15px] font-medium transition-colors duration-150 ease-out',
								ativo ? 'bg-strong text-strong-ink' : 'text-ink-2 hover:bg-muted hover:text-ink',
								foco
							]}
						>
							<Icone nome={item.icone} tamanho={20} />
							{item.rotulo}
						</a>
					</li>
				{/each}
			</ul>
		</nav>

		{#if nav.secao}
			<div class="flex min-h-0 flex-1 flex-col border-t border-line pt-4">
				{@render nav.secao()}
			</div>
		{:else}
			<div class="flex-1"></div>
		{/if}

		<footer class="flex items-center gap-2 border-t border-line pt-4">
			<a
				href={ITEM_CONTA.href}
				aria-current={itemAtivo(page.url.pathname, ITEM_CONTA.href) ? 'page' : undefined}
				onclick={() => nav.fechar()}
				class={[
					'flex min-h-11 min-w-0 flex-1 items-center gap-2.5 rounded-full py-1 pr-3 pl-1 transition-colors duration-150 ease-out hover:bg-muted',
					foco
				]}
			>
				<span
					class="grid size-9 shrink-0 place-items-center rounded-full bg-primary-soft text-primary-soft-ink"
				>
					<Icone nome="usuario" tamanho={18} />
				</span>
				<span class="truncate text-sm font-medium text-ink">{ITEM_CONTA.rotulo}</span>
			</a>
			<AlternarTema class="size-11 border-transparent bg-transparent" />
			<form method="POST" action="/sair" onsubmit={limparCache}>
				<BotaoIcone
					type="submit"
					icone="sair"
					rotulo="Sair"
					class="size-11 border-transparent bg-transparent"
				/>
			</form>
		</footer>
	</div>
</dialog>
