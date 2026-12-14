<script lang="ts">
	import { page } from '$app/state';
	import simbolo from '#lib/assets/brand/aivo-simbolo.svg';
	import { ITEM_CONTA, type ItemNavegacao } from '#lib/navegacao.ts';
	import { AlternarTema, Icone } from '#componentes/ui/index.ts';

	/**
	 * Sidebar de ícones (DESIGN.md, seção 7): pílula vertical `card` de ~72px com o símbolo aivo
	 * no topo, os itens do papel, e embaixo tema, conta (avatar) e sair. No mobile vira bottom bar.
	 */
	let { itens, class: classe = '' }: { itens: ItemNavegacao[]; class?: string } = $props();

	function ativo(href: string): boolean {
		const caminho = page.url.pathname;
		return caminho === href || caminho.startsWith(`${href}/`);
	}

	const base =
		'grid size-10 place-items-center rounded-full transition-colors duration-150 ease-out focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none';
</script>

<aside
	class={[
		// mobile: bottom bar fixa; desktop: pílula vertical que acompanha a rolagem
		'fixed inset-x-3 bottom-3 z-40 md:sticky md:inset-auto md:top-4 md:bottom-auto md:z-auto md:h-[calc(100dvh-2rem-2rem)] md:w-[72px] md:shrink-0 md:self-start',
		classe
	]}
>
	<nav
		aria-label="Navegação principal"
		class="flex items-center justify-between gap-1 rounded-full border border-line bg-card px-3 py-2 shadow-card md:h-full md:flex-col md:justify-start md:px-0 md:py-4"
	>
		<a
			href="/"
			aria-label="aivo, início"
			class="grid size-10 shrink-0 place-items-center rounded-tile bg-primary-soft focus-visible:ring-2 focus-visible:ring-primary focus-visible:outline-none max-md:hidden"
		>
			<img src={simbolo} alt="" width="26" height="26" />
		</a>

		<ul class="flex items-center gap-1 md:mt-6 md:flex-col md:gap-2">
			{#each itens as item (item.href)}
				{@const selecionado = ativo(item.href)}
				<li>
					<a
						href={item.href}
						title={item.rotulo}
						aria-label={item.rotulo}
						aria-current={selecionado ? 'page' : undefined}
						class={[
							base,
							selecionado ? 'bg-strong text-strong-ink' : 'text-ink-2 hover:bg-muted hover:text-ink'
						]}
					>
						<Icone nome={item.icone} tamanho={20} />
					</a>
				</li>
			{/each}
		</ul>

		<div
			class="flex items-center gap-1 md:mt-auto md:flex-col md:gap-2 md:border-t md:border-line md:pt-4"
		>
			<AlternarTema class="border-transparent bg-transparent" />
			<a
				href={ITEM_CONTA.href}
				title={ITEM_CONTA.rotulo}
				aria-label={ITEM_CONTA.rotulo}
				aria-current={ativo(ITEM_CONTA.href) ? 'page' : undefined}
				class={[
					base,
					ativo(ITEM_CONTA.href)
						? 'bg-strong text-strong-ink'
						: 'bg-primary-soft text-primary-soft-ink hover:bg-muted'
				]}
			>
				<Icone nome="usuario" tamanho={18} />
			</a>
			<form method="POST" action="/sair">
				<button
					type="submit"
					title="Sair"
					aria-label="Sair"
					class={[base, 'text-ink-2 hover:bg-muted hover:text-ink']}
				>
					<Icone nome="sair" tamanho={20} />
				</button>
			</form>
		</div>
	</nav>
</aside>
