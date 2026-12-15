<script lang="ts">
	import Badge from '#componentes/ui/badge.svelte';
	import type { EstadoAvatar, Fonte } from '#tipos/index.ts';
	import AvaliacaoResposta from './avaliacao-resposta.svelte';
	import AvatarLivro from './avatar-livro.svelte';
	import ChipFonte from './chip-fonte.svelte';
	import ConteudoMarkdown from './conteudo-markdown.svelte';
	import IndicadorDigitacao from './indicador-digitacao.svelte';

	/**
	 * Resposta do tutor (DESIGN.md, seção 7): card `lavender-soft` com borda `line` e o livro
	 * como avatar (seção 7.2): aberto e girando enquanto busca, aberto enquanto escreve e
	 * fechado quando a resposta fica pronta. Texto em markdown (RF-32), fontes no fim (RF-31) e avaliação (RF-33).
	 * Resposta pronta sem fonte aparece como tal; nenhuma fonte é inventada no front (RN-05).
	 * No mobile não há card: o texto ocupa a coluna inteira, com o livro acima (MOBILE.md, 4.2).
	 */
	let {
		conteudo,
		fontes,
		gerando = false,
		nomeTutor = 'Tutor',
		avaliacao = null,
		avaliavel = false,
		onavaliar,
		onabrirfonte,
		podeAbrirFonte
	}: {
		conteudo: string;
		fontes: Fonte[];
		gerando?: boolean;
		nomeTutor?: string;
		avaliacao?: number | null;
		avaliavel?: boolean;
		onavaliar?: (valor: 1 | -1) => void;
		onabrirfonte?: (fonte: Fonte) => void;
		/** Diz se a fonte pode ser aberta (ex.: o aluno só abre arquivo publicado, RN-19). Sem ela, todas. */
		podeAbrirFonte?: (fonte: Fonte) => boolean;
	} = $props();

	const estado = $derived<EstadoAvatar>(
		gerando ? (conteudo ? 'respondendo' : 'processando') : 'inativo'
	);
</script>

<article
	class="flex flex-col gap-2 md:max-w-[min(100%,46rem)] md:flex-row md:items-start md:gap-2.5"
	aria-label="Resposta de {nomeTutor}"
>
	<AvatarLivro {estado} tamanho={32} class="mt-0.5" />
	<div
		class="flex min-w-0 flex-1 flex-col gap-3 md:rounded-[18px] md:rounded-tl-md md:border md:border-line md:bg-lavender-soft md:px-4 md:py-3"
		aria-busy={gerando}
	>
		<p class="text-xs font-semibold text-ink-2 max-md:sr-only">{nomeTutor}</p>

		{#if conteudo}
			<ConteudoMarkdown texto={conteudo} />
		{/if}
		{#if gerando}
			<IndicadorDigitacao />
		{:else if fontes.length}
			<!-- No mobile, várias fontes rolam na horizontal (MOBILE.md, seção 4.2) -->
			<ul
				class="flex flex-wrap gap-2 max-md:-mx-1 max-md:flex-nowrap max-md:overflow-x-auto max-md:px-1 max-md:py-1"
				aria-label="Fontes da resposta"
			>
				{#each fontes as fonte, i (`${fonte.material_id}-${fonte.pagina}-${i}`)}
					<li class="max-w-full max-md:shrink-0">
						<ChipFonte
							{fonte}
							onabrir={podeAbrirFonte?.(fonte) === false ? undefined : onabrirfonte}
						/>
					</li>
				{/each}
			</ul>
		{:else}
			<div><Badge>Sem fonte no material da disciplina</Badge></div>
		{/if}

		{#if !gerando && avaliavel && onavaliar}
			<div class="flex items-center justify-between gap-2 border-t border-line pt-2">
				<span class="text-xs text-ink-2">Esta resposta ajudou?</span>
				<AvaliacaoResposta valor={avaliacao} {onavaliar} />
			</div>
		{/if}
	</div>
</article>
