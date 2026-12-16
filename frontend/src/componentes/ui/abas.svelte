<script lang="ts" module>
	export interface ItemAba {
		rotulo: string;
		href: string;
	}
</script>

<script lang="ts">
	import { tick } from 'svelte';
	import { cn } from '#lib/classes.ts';
	import { page } from '$app/state';

	/**
	 * Navegação por abas em pílula (links). O item ativo vem da URL: é o primeiro cujo
	 * `href` é o caminho atual ou prefixo dele. `ativo` força a seleção (ex.: na rota /design).
	 * Quando não cabem na tela, as abas rolam na horizontal e a aberta é trazida para dentro dela.
	 * `bordaABorda`: no mobile a faixa vai de borda a borda da tela, para ficar claro que rola.
	 */
	let {
		itens,
		rotulo = 'Seções',
		ativo = undefined,
		bordaABorda = false,
		class: classe = ''
	}: {
		itens: ItemAba[];
		rotulo?: string;
		ativo?: string;
		bordaABorda?: boolean;
		class?: string;
	} = $props();

	let faixa = $state<HTMLElement>();

	$effect(() => {
		void page.url.pathname;
		void ativo;
		void tick().then(() => {
			const aberta = faixa?.querySelector<HTMLElement>('[aria-current="page"]');
			if (!faixa || !aberta || faixa.scrollWidth <= faixa.clientWidth) return;
			faixa.scrollTo({
				left: aberta.offsetLeft - (faixa.clientWidth - aberta.offsetWidth) / 2,
				behavior: 'instant'
			});
		});
	});

	function estaAtivo(href: string): boolean {
		if (ativo !== undefined) return ativo === href;
		const caminho = page.url.pathname;
		return caminho === href || caminho.startsWith(`${href}/`);
	}
</script>

<nav
	bind:this={faixa}
	aria-label={rotulo}
	class={cn(
		// contain: a faixa não alarga o pai com a largura das abas; rola dentro dele
		'max-w-full overflow-x-auto [contain:inline-size] [scrollbar-width:none] [&::-webkit-scrollbar]:hidden',
		bordaABorda &&
			'-mx-4 max-w-none px-4 min-[400px]:-mx-5 min-[400px]:px-5 md:mx-0 md:max-w-full md:px-0',
		classe
	)}
>
	<ul class="inline-flex gap-1 rounded-full border border-line bg-card p-1">
		{#each itens as item (item.href)}
			{@const selecionado = estaAtivo(item.href)}
			<li>
				<a
					href={item.href}
					aria-current={selecionado ? 'page' : undefined}
					class={[
						// 44px no mobile (alvo de toque), 36px do md para cima
						'inline-flex h-11 items-center rounded-full px-4 text-sm font-medium whitespace-nowrap transition-colors duration-150 ease-out md:h-9',
						'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none',
						selecionado ? 'bg-strong text-strong-ink' : 'text-ink-2 hover:bg-muted hover:text-ink'
					]}
				>
					{item.rotulo}
				</a>
			</li>
		{/each}
	</ul>
</nav>
