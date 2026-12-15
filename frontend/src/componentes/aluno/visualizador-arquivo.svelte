<script lang="ts">
	import { onMount } from 'svelte';
	import ConteudoMarkdown from '#componentes/chat/conteudo-markdown.svelte';
	import { Aviso, Botao, Carregando, Icone } from '#componentes/ui/index.ts';
	import LeitorPdf from './leitor-pdf.svelte';
	import { ErroApi } from '#lib/api-client.ts';
	import { cn } from '#lib/classes.ts';
	import { materiaisApi } from '#lib/api/materiais.ts';
	import { ehTexto } from '#lib/materiais.ts';
	import type { MaterialPublicado } from '#tipos/materiais.ts';

	/**
	 * Arquivo publicado aberto pelo aluno (UC-26, UC-27). O link vem do storage (URL
	 * temporária, RN-19 conferida no backend): PDF no leitor do navegador; TXT e Markdown
	 * lidos e mostrados formatados, porque o navegador baixaria o `.md` em vez de mostrar.
	 * O PDF é desenhado pelo app (`leitor-pdf`), igual no computador e no celular: o leitor do
	 * navegador não respeita o tamanho do quadro (e no celular nem abre o arquivo).
	 */
	let {
		disciplinaId,
		arquivo,
		pagina = null,
		class: classe = ''
	}: {
		disciplinaId: string;
		arquivo: MaterialPublicado;
		/** Página citada numa fonte (RF-36): o leitor de PDF do navegador abre nela. */
		pagina?: number | null;
		class?: string;
	} = $props();

	let url = $state<string | null>(null);
	let texto = $state<string | null>(null);
	let erro = $state<string | null>(null);
	let carregando = $state(true);

	async function abrir() {
		carregando = true;
		erro = null;
		try {
			const link = await materiaisApi.urlDownloadPublicado(disciplinaId, arquivo.id);
			url = link.url;
			if (ehTexto(arquivo.mime)) {
				const resposta = await fetch(link.url);
				if (!resposta.ok) throw new Error('falha ao ler');
				texto = await resposta.text();
			}
		} catch (e) {
			erro =
				e instanceof ErroApi
					? e.mensagem
					: 'Não foi possível abrir o arquivo. Tente de novo ou baixe o arquivo.';
		} finally {
			carregando = false;
		}
	}

	onMount(() => void abrir());
</script>

<section
	aria-label={arquivo.titulo}
	class={cn(
		'flex h-full min-h-0 flex-col overflow-hidden rounded-card border border-line bg-card shadow-card',
		classe
	)}
>
	<header class="flex items-center gap-3 border-b border-line px-4 py-3 sm:px-5">
		<span
			class="grid size-9 shrink-0 place-items-center rounded-tile bg-primary-soft text-primary-soft-ink"
		>
			<Icone nome="documento" tamanho={18} />
		</span>
		<h2 class="min-w-0 flex-1 truncate text-[15px] font-semibold text-ink">{arquivo.titulo}</h2>
		{#if url}
			<!-- URL temporária do storage (outro domínio): não é rota do app, não passa por resolve() -->
			<!-- eslint-disable svelte/no-navigation-without-resolve -->
			<a
				href={url}
				target="_blank"
				rel="noopener"
				download
				class="inline-flex h-10 items-center gap-2 rounded-full px-4 text-sm font-semibold text-ink-2 transition-colors duration-150 ease-out hover:bg-muted hover:text-ink focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none"
			>
				<Icone nome="upload" tamanho={18} class="rotate-180" />
				Baixar
			</a>
			<!-- eslint-enable svelte/no-navigation-without-resolve -->
		{/if}
	</header>

	<div class="min-h-0 flex-1">
		{#if carregando}
			<Carregando tipo="skeleton" linhas={6} rotulo="Abrindo o arquivo…" class="p-5" />
		{:else if erro}
			<div class="flex flex-col items-start gap-3 p-5">
				<Aviso>{erro}</Aviso>
				<Botao variante="secundario" onclick={() => void abrir()}>
					<Icone nome="recarregar" tamanho={18} />
					Tentar de novo
				</Botao>
			</div>
		{:else if texto !== null}
			<div class="h-full overflow-y-auto px-5 py-4 sm:px-8 sm:py-6">
				{#if arquivo.mime === 'text/markdown'}
					<ConteudoMarkdown {texto} />
				{:else}
					<pre class="font-sans text-sm leading-relaxed whitespace-pre-wrap text-ink">{texto}</pre>
				{/if}
			</div>
		{:else if url}
			<LeitorPdf {url} titulo={arquivo.titulo} {pagina} />
		{/if}
	</div>
</section>
