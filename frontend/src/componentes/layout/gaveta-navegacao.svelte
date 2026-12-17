<script module lang="ts">
	// A cascata dos itens roda só na primeira abertura da sessão (MOBILE.md, seção 3.2)
	let jaAbriu = false;
</script>

<script lang="ts">
	import { afterNavigate } from '$app/navigation';
	import { page } from '$app/state';
	import { MediaQuery } from 'svelte/reactivity';
	import simbolo from '#lib/assets/brand/aivo-simbolo.svg';
	import { limparCache } from '#lib/cache-sessao.ts';
	import { ITEM_CONTA, itemAtivo, type ItemNavegacao } from '#lib/navegacao.ts';
	import { AlternarTema, BotaoIcone, Gaveta, Icone } from '#componentes/ui/index.ts';
	import { storeNavegacaoMobile as nav } from '#store/store-navegacao-mobile.svelte.ts';

	/**
	 * Gaveta lateral do mobile (docs/design/MOBILE.md, seção 3): reúne os itens do papel, a seção
	 * emprestada pela página (ex.: conversas do chat) e, no rodapé, conta, tema e sair.
	 * A moldura, a animação e o arrasto para fechar são da `Gaveta`; aqui fica o conteúdo, o estado
	 * no `storeNavegacaoMobile` e o arrasto a partir da borda esquerda, que abre.
	 */
	let { itens, id }: { itens: ItemNavegacao[]; id: string } = $props();

	let cascata = $state(false);

	const desktop = new MediaQuery('min-width: 768px');

	function aoAbrir() {
		cascata = !jaAbriu;
		jaAbriu = true;
	}

	// No desktop a navegação é o IconRail: a gaveta não fica aberta por trás
	$effect(() => {
		if (desktop.current) nav.fechar();
	});

	afterNavigate(() => nav.fechar());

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

<Gaveta
	bind:aberta={() => nav.gavetaAberta, (valor) => (valor ? nav.abrir() : nav.fechar())}
	{id}
	titulo="Menu"
	rotuloFechar="Fechar menu"
	aoabrir={aoAbrir}
>
	{#snippet cabecalho()}
		<a href="/" class={['flex min-h-11 items-center gap-2.5 rounded-tile', foco]}>
			<span class="grid size-9 place-items-center rounded-tile bg-primary-soft">
				<img src={simbolo} alt="" width="22" height="22" />
			</span>
			<span class="font-display text-lg font-bold tracking-[-0.01em]">aivo</span>
		</a>
	{/snippet}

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
</Gaveta>
