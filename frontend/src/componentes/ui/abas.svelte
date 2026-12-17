<script lang="ts" module>
	import type { NomeIcone } from './icones.ts';

	/** Com `href`, a aba é um link (navegação); sem, é um botão que filtra na própria tela. */
	export interface ItemAba {
		rotulo: string;
		href?: string;
		/** Identifica a aba-botão em `ativo` e `onselecionar`. Padrão: o rótulo. */
		valor?: string;
		/** Ícone do conceito da seção (o mesmo da navegação e dos KPIs). */
		icone?: NomeIcone;
	}
</script>

<script lang="ts">
	import { tick } from 'svelte';
	import { cn } from '#lib/classes.ts';
	import { page } from '$app/state';
	import Icone from './icone.svelte';

	/**
	 * Abas em pílula: navegação entre seções (links) ou filtro na tela (botões, com
	 * `aria-pressed`). Item ativo em `strong`. Com links, o ativo vem da URL (o primeiro
	 * cujo `href` é o caminho atual ou prefixo dele), a não ser que `ativo` seja passado.
	 * `fundo="muted"` é a variante dentro de card; `cheia` divide a largura igualmente.
	 * Quando não cabem na tela, as abas rolam na horizontal, esmaecem nas bordas no mobile e a
	 * aberta é trazida para dentro dela.
	 * `bordaABorda`: no mobile a faixa vai de borda a borda da tela, para ficar claro que rola.
	 */
	let {
		itens,
		rotulo = 'Seções',
		ativo = undefined,
		onselecionar = undefined,
		fundo = 'card',
		cheia = false,
		substituirHistorico = false,
		bordaABorda = false,
		class: classe = ''
	}: {
		itens: ItemAba[];
		rotulo?: string;
		ativo?: string;
		onselecionar?: (valor: string) => void;
		fundo?: 'card' | 'muted';
		cheia?: boolean;
		/** Troca a URL sem criar entrada no histórico nem rolar a página (abas de um formulário). */
		substituirHistorico?: boolean;
		bordaABorda?: boolean;
		class?: string;
	} = $props();

	let faixa = $state<HTMLElement>();

	// Traz a aba aberta (link com aria-current ou botão com aria-pressed) para dentro da faixa
	$effect(() => {
		void page.url.pathname;
		void ativo;
		void tick().then(() => {
			const aberta = faixa?.querySelector<HTMLElement>(
				'[aria-current="page"], [aria-pressed="true"]'
			);
			if (!faixa || !aberta || faixa.scrollWidth <= faixa.clientWidth) return;
			faixa.scrollTo({
				left: aberta.offsetLeft - (faixa.clientWidth - aberta.offsetWidth) / 2,
				behavior: 'instant'
			});
		});
	});

	const navegacao = $derived(itens.some((i) => i.href));
	const chave = (item: ItemAba) => item.href ?? item.valor ?? item.rotulo;

	function estaAtivo(item: ItemAba): boolean {
		if (ativo !== undefined) return ativo === chave(item);
		if (!item.href) return false;
		const caminho = page.url.pathname;
		return caminho === item.href || caminho.startsWith(`${item.href}/`);
	}

	const estiloItem = (selecionado: boolean) => [
		// 44px no mobile (alvo de toque), 36px do md para cima
		'inline-flex h-11 items-center justify-center gap-2 rounded-full px-4 text-sm font-medium whitespace-nowrap tabular-nums transition-colors duration-150 ease-out md:h-9',
		'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none',
		cheia && 'w-full',
		selecionado
			? 'bg-strong text-strong-ink'
			: fundo === 'card'
				? 'text-ink-2 hover:bg-muted hover:text-ink'
				: 'text-ink-2 hover:text-ink'
	];
</script>

<svelte:element
	this={navegacao ? 'nav' : 'div'}
	bind:this={faixa}
	role={navegacao ? undefined : 'group'}
	aria-label={rotulo}
	class={cn(
		// contain: a faixa não alarga o pai com a largura das abas; rola dentro dele
		'max-w-full overflow-x-auto [contain:inline-size] [scrollbar-width:none] [&::-webkit-scrollbar]:hidden',
		!cheia &&
			'max-md:[mask-image:linear-gradient(to_right,transparent,black_16px,black_calc(100%-16px),transparent)]',
		bordaABorda &&
			'-mx-4 max-w-none px-4 min-[400px]:-mx-5 min-[400px]:px-5 md:mx-0 md:max-w-full md:px-0',
		classe
	)}
>
	<ul
		class={[
			'gap-1 rounded-full p-1',
			cheia ? 'grid auto-cols-fr grid-flow-col' : 'inline-flex',
			fundo === 'card' ? 'border border-line bg-card' : 'bg-muted'
		]}
	>
		{#each itens as item (chave(item))}
			{@const selecionado = estaAtivo(item)}
			<li>
				{#if item.href}
					<a
						href={item.href}
						aria-current={selecionado ? 'page' : undefined}
						data-sveltekit-replacestate={substituirHistorico ? '' : undefined}
						data-sveltekit-noscroll={substituirHistorico ? '' : undefined}
						class={estiloItem(selecionado)}
					>
						{#if item.icone}<Icone nome={item.icone} tamanho={16} />{/if}
						{item.rotulo}
					</a>
				{:else}
					<button
						type="button"
						aria-pressed={selecionado}
						onclick={() => onselecionar?.(chave(item))}
						class={estiloItem(selecionado)}
					>
						{#if item.icone}<Icone nome={item.icone} tamanho={16} />{/if}
						{item.rotulo}
					</button>
				{/if}
			</li>
		{/each}
	</ul>
</svelte:element>
