<script lang="ts">
	import { page } from '$app/state';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { Abas, Badge, type ItemAba } from '#componentes/ui/index.ts';
	import { ROTA_SECAO_ALUNO, SECOES_ALUNO } from '#lib/materiais.ts';
	import type { SecaoAluno } from '#tipos/materiais.ts';
	import type { LayoutProps } from './$types';

	/**
	 * Disciplina do aluno: conversa com o tutor (UC-18) e os arquivos publicados pelo professor
	 * (UC-26). "Provas antigas" só aparece quando o professor liberou alguma (RN-19).
	 */
	let { data, children }: LayoutProps = $props();

	const disciplina = $derived(data.disciplina);
	const base = $derived(`/minhas-disciplinas/${disciplina.id}`);
	const abrindoArquivo = $derived(page.url.pathname.startsWith(`${base}/arquivos/`));
	const temProvas = $derived(data.publicados.some((m) => m.secoes.includes('provas_antigas')));

	const itens: ItemAba[] = $derived([
		{ rotulo: 'Tutor', href: base, icone: 'tutor' },
		...(['listas', 'acompanhamento', 'provas_antigas'] as SecaoAluno[])
			.filter((secao) => secao !== 'provas_antigas' || temProvas)
			.map((secao) => ({
				rotulo: secao === 'acompanhamento' ? 'Materiais' : SECOES_ALUNO[secao].rotulo,
				href: `${base}/${ROTA_SECAO_ALUNO[secao]}`,
				icone: SECOES_ALUNO[secao].icone
			}))
	]);

	// A aba "Tutor" é prefixo das outras: a ativa é escolhida aqui. No visualizador de
	// arquivo, `?de=` diz de qual aba o aluno veio.
	const ativo = $derived.by(() => {
		const caminho = page.url.pathname;
		const secao = itens
			.slice(1)
			.find((i) => caminho === i.href || caminho.startsWith(`${i.href}/`));
		if (secao) return secao.href;
		if (caminho.startsWith(`${base}/arquivos/`)) {
			const de = page.url.searchParams.get('de');
			return itens.find((i) => de && i.href === `${base}/${de}`)?.href ?? '';
		}
		return base;
	});
</script>

{#if abrindoArquivo}
	<!-- Arquivo aberto: só o documento, sem cabeçalho nem abas (a página traz o "Voltar") -->
	{@render children()}
{:else}
	<div class="flex flex-col gap-4">
		<!-- Na aba do tutor o chat ocupa a tela no mobile: o título vai fixo para a barra (MOBILE.md, 4) -->
		<PageHeader
			titulo={disciplina.nome}
			compacto={ativo === base}
			subtitulo={[disciplina.codigo, disciplina.periodo].filter(Boolean).join(' · ') ||
				'Converse com o tutor e estude pelos materiais da disciplina.'}
		>
			{#snippet acoes()}
				{#if disciplina.arquivada}
					<Badge>Arquivada</Badge>
				{/if}
			{/snippet}
		</PageHeader>

		<!-- No mobile a faixa vai de borda a borda, como na disciplina do professor -->
		<div class="-mx-4 min-[400px]:-mx-5 md:mx-0">
			<Abas {itens} {ativo} rotulo="Seções da disciplina" class="px-4 min-[400px]:px-5 md:px-0" />
		</div>

		{@render children()}
	</div>
{/if}
