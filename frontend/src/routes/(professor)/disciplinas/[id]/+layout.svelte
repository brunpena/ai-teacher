<script lang="ts">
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
</script>

<Abas {itens} rotulo="Seções da disciplina" bordaABorda />

{@render children()}
