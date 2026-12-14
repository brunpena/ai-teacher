<script lang="ts">
	import simbolo from '#lib/assets/brand/aivo-simbolo.svg';
	import Badge from '#componentes/ui/badge.svelte';
	import type { Fonte } from '#tipos/index.ts';
	import AvaliacaoResposta from './avaliacao-resposta.svelte';
	import ChipFonte from './chip-fonte.svelte';
	import ConteudoMarkdown from './conteudo-markdown.svelte';
	import IndicadorDigitacao from './indicador-digitacao.svelte';

	/**
	 * Resposta do tutor (DESIGN.md, seção 7): card `lavender-soft` com borda `line` e o símbolo
	 * aivo como avatar. Texto em markdown (RF-32), fontes no fim (RF-31) e avaliação (RF-33).
	 * Resposta pronta sem fonte aparece como tal; nenhuma fonte é inventada no front (RN-05).
	 */
	let {
		conteudo,
		fontes,
		gerando = false,
		nomeTutor = 'Tutor',
		avaliacao = null,
		avaliavel = false,
		onavaliar,
		onabrirfonte
	}: {
		conteudo: string;
		fontes: Fonte[];
		gerando?: boolean;
		nomeTutor?: string;
		avaliacao?: number | null;
		avaliavel?: boolean;
		onavaliar?: (valor: 1 | -1) => void;
		onabrirfonte?: (fonte: Fonte) => void;
	} = $props();
</script>

<article
	class="flex max-w-[min(100%,46rem)] items-start gap-2.5"
	aria-label="Resposta de {nomeTutor}"
>
	<span
		aria-hidden="true"
		class="mt-0.5 grid size-8 shrink-0 place-items-center rounded-full bg-primary-soft"
	>
		<img src={simbolo} alt="" width="18" height="18" />
	</span>
	<div
		class="flex min-w-0 flex-1 flex-col gap-3 rounded-[18px] rounded-tl-md border border-line bg-lavender-soft px-4 py-3"
		aria-busy={gerando}
	>
		<p class="text-xs font-semibold text-ink-2">{nomeTutor}</p>

		{#if conteudo}
			<ConteudoMarkdown texto={conteudo} />
		{/if}
		{#if gerando}
			<IndicadorDigitacao />
		{:else if fontes.length}
			<ul class="flex flex-wrap gap-2" aria-label="Fontes da resposta">
				{#each fontes as fonte, i (`${fonte.material_id}-${fonte.pagina}-${i}`)}
					<li class="max-w-full"><ChipFonte {fonte} onabrir={onabrirfonte} /></li>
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
