<script lang="ts">
	import { page } from '$app/state';
	import simbolo from '#lib/assets/brand/aivo-simbolo.svg';
	import { limparCache } from '#lib/cache-sessao.ts';
	import { ITEM_CONTA, itemAtivo, type ItemNavegacao } from '#lib/navegacao.ts';
	import { AlternarTema, Icone } from '#componentes/ui/index.ts';

	/**
	 * Sidebar de ícones (DESIGN.md, seção 7): pílula vertical `card` de ~72px com o símbolo aivo
	 * no topo, os itens do papel, e embaixo tema, conta (avatar) e sair. Só do `md` para cima: no
	 * mobile a navegação é a bolinha + gaveta (docs/design/MOBILE.md).
	 */
	let { itens, class: classe = '' }: { itens: ItemNavegacao[]; class?: string } = $props();

	const ativo = (href: string) => itemAtivo(page.url.pathname, href);

	const base =
		'grid size-10 place-items-center rounded-full transition-colors duration-150 ease-out focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none';
</script>

<aside
	class={[
		// pílula vertical que acompanha a rolagem; some no mobile
		// em telas baixas (celular deitado) a moldura encolhe: o rail acompanha e rola se faltar altura
		'sticky top-4 hidden h-[calc(100dvh-2rem-2rem)] w-[72px] shrink-0 self-start md:block',
		'[@media(max-height:560px)]:top-2 [@media(max-height:560px)]:h-[calc(100dvh-1rem-1rem)]',
		classe
	]}
>
	<nav
		aria-label="Navegação principal"
		class="flex h-full flex-col items-center gap-1 overflow-y-auto rounded-full border border-line bg-card py-4 shadow-card [scrollbar-width:none] [@media(max-height:560px)]:py-3 [&::-webkit-scrollbar]:hidden"
	>
		<a
			href="/"
			aria-label="aivo, início"
			class="grid size-10 shrink-0 place-items-center rounded-tile bg-primary-soft focus-visible:ring-2 focus-visible:ring-primary focus-visible:outline-none"
		>
			<img src={simbolo} alt="" width="26" height="26" />
		</a>

		<ul
			class="mt-6 flex flex-col items-center gap-2 [@media(max-height:560px)]:mt-3 [@media(max-height:560px)]:gap-1"
		>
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
			class="mt-auto flex flex-col items-center gap-2 border-t border-line pt-4 [@media(max-height:560px)]:gap-1 [@media(max-height:560px)]:pt-2"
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
			<form method="POST" action="/sair" onsubmit={limparCache}>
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
