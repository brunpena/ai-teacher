<script lang="ts">
	import { page } from '$app/state';
	import { Abas } from '#componentes/ui/index.ts';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	const base = $derived(`/disciplinas/${page.params.id}`);
	const itens = $derived([
		{ rotulo: 'Painel', href: `${base}/painel` },
		{ rotulo: 'Materiais', href: `${base}/materiais` },
		{ rotulo: 'Tutor', href: `${base}/tutor` },
		{ rotulo: 'Testar tutor', href: `${base}/testar` },
		{ rotulo: 'Acesso e alunos', href: `${base}/acesso` }
	]);
</script>

<Abas {itens} rotulo="Seções da disciplina" />

{@render children()}
