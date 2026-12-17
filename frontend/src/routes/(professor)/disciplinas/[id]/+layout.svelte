<script lang="ts">
	import { tick } from 'svelte';
	import { page } from '$app/state';
	import { Abas, type ItemAba } from '#componentes/ui/index.ts';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	const base = $derived(`/disciplinas/${page.params.id}`);
	const itens: ItemAba[] = $derived([
		{ rotulo: 'Painel', href: `${base}/painel`, icone: 'painel' },
		{ rotulo: 'Material do tutor', href: `${base}/materiais`, icone: 'material' },
		{ rotulo: 'Listas', href: `${base}/listas`, icone: 'lista' },
		{ rotulo: 'Acompanhamento', href: `${base}/acompanhamento`, icone: 'acompanhamento' },
		{ rotulo: 'Provas antigas', href: `${base}/provas-antigas`, icone: 'prova' },
		{ rotulo: 'Tutor', href: `${base}/tutor`, icone: 'tutor' },
		{ rotulo: 'Testar tutor', href: `${base}/testar`, icone: 'testar' },
		{ rotulo: 'Acesso e alunos', href: `${base}/acesso`, icone: 'acesso' }
	]);

	// No mobile as abas rolam na horizontal: a aba aberta é trazida para dentro da tela.
	let faixa = $state<HTMLDivElement>();
	$effect(() => {
		void page.url.pathname;
		void tick().then(() => {
			const ativa = faixa?.querySelector<HTMLElement>('[aria-current="page"]');
			const nav = ativa?.closest('nav');
			if (!ativa || !nav || nav.scrollWidth <= nav.clientWidth) return;
			nav.scrollTo({
				left: ativa.offsetLeft - (nav.clientWidth - ativa.offsetWidth) / 2,
				behavior: 'instant'
			});
		});
	});
</script>

<!-- No mobile a faixa vai de borda a borda da tela, para ficar claro que ela rola -->
<div bind:this={faixa} class="-mx-4 min-[400px]:-mx-5 md:mx-0">
	<Abas
		{itens}
		rotulo="Seções da disciplina"
		class="px-4 min-[400px]:px-5 md:px-0"
	/>
</div>

{@render children()}
