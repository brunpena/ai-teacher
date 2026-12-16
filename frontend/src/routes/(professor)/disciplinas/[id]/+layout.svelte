<script lang="ts">
	import { page } from '$app/state';
	import { Abas } from '#componentes/ui/index.ts';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	const base = $derived(`/disciplinas/${page.params.id}`);
	const itens = $derived([
		{ rotulo: 'Painel', href: `${base}/painel` },
		{ rotulo: 'Material do tutor', href: `${base}/materiais` },
		{ rotulo: 'Listas', href: `${base}/listas` },
		{ rotulo: 'Acompanhamento', href: `${base}/acompanhamento` },
		{ rotulo: 'Provas antigas', href: `${base}/provas-antigas` },
		{ rotulo: 'Tutor', href: `${base}/tutor` },
		{ rotulo: 'Testar tutor', href: `${base}/testar` },
		{ rotulo: 'Acesso e alunos', href: `${base}/acesso` }
	]);
</script>

<Abas {itens} rotulo="Seções da disciplina" bordaABorda />

{@render children()}
