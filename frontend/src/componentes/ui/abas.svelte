<script lang="ts" module>
	export interface ItemAba {
		rotulo: string;
		href: string;
	}
</script>

<script lang="ts">
	import { page } from '$app/state';

	/**
	 * Navegação por abas em pílula (links). O item ativo vem da URL: é o primeiro cujo
	 * `href` é o caminho atual ou prefixo dele. `ativo` força a seleção (ex.: na rota /design).
	 */
	let {
		itens,
		rotulo = 'Seções',
		ativo = undefined,
		class: classe = ''
	}: { itens: ItemAba[]; rotulo?: string; ativo?: string; class?: string } = $props();

	function estaAtivo(href: string): boolean {
		if (ativo !== undefined) return ativo === href;
		const caminho = page.url.pathname;
		return caminho === href || caminho.startsWith(`${href}/`);
	}
</script>

<nav aria-label={rotulo} class={['max-w-full overflow-x-auto', classe]}>
	<ul class="inline-flex gap-1 rounded-full border border-line bg-card p-1">
		{#each itens as item (item.href)}
			{@const selecionado = estaAtivo(item.href)}
			<li>
				<a
					href={item.href}
					aria-current={selecionado ? 'page' : undefined}
					class={[
						'inline-flex h-9 items-center rounded-full px-4 text-sm font-medium whitespace-nowrap transition-colors duration-150 ease-out',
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
