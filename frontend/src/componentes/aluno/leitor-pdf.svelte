<script lang="ts">
	import { onMount, tick } from 'svelte';
	import type { Attachment } from 'svelte/attachments';
	import type { PDFDocumentProxy, RenderTask } from 'pdfjs-dist';
	import workerUrl from 'pdfjs-dist/build/pdf.worker.min.mjs?url';
	import { Aviso, Carregando } from '#componentes/ui/index.ts';

	/**
	 * PDF desenhado pelo próprio app (pdf.js), página por página, na largura da caixa, com
	 * margem e centralizado, no computador e no celular: o leitor de PDF do navegador não
	 * respeita o tamanho do quadro (e no celular nem mostra o arquivo). Só desenha as páginas perto da tela e
	 * redesenha quando a largura muda.
	 */
	let {
		url,
		titulo,
		pagina = null
	}: {
		url: string;
		titulo: string;
		/** Página citada numa fonte (RF-36): o leitor abre rolado nela. */
		pagina?: number | null;
	} = $props();

	const id = $props.id();
	const MARGEM = 12; // p-3
	const LARGURA_MAXIMA = 860;

	let pdf = $state.raw<PDFDocumentProxy | null>(null);
	let proporcoes = $state.raw<number[]>([]); // altura / largura de cada página
	let erro = $state<string | null>(null);
	let rolagem = $state<HTMLDivElement>();
	let larguraCaixa = $state(0);
	// Largura em que as páginas são desenhadas: só muda depois que o redimensionamento para
	let largura = $state(0);

	$effect(() => {
		const alvo = Math.min(Math.max(larguraCaixa - MARGEM * 2, 0), LARGURA_MAXIMA);
		if (!largura) {
			largura = alvo;
			return;
		}
		const espera = setTimeout(() => (largura = alvo), 150);
		return () => clearTimeout(espera);
	});

	/** Desenha a página quando ela chega perto da tela, na largura atual. */
	function folha(numero: number): Attachment<HTMLLIElement> {
		return (el) => {
			const doc = pdf;
			const w = largura;
			if (!doc || !w || !rolagem) return;
			const canvas = el.querySelector('canvas');
			if (!canvas) return;

			let tarefa: RenderTask | null = null;
			let feita = false;

			async function desenhar() {
				if (feita || !doc) return;
				feita = true;
				try {
					const p = await doc.getPage(numero);
					const base = p.getViewport({ scale: 1 });
					const nitidez = Math.min(window.devicePixelRatio || 1, 2);
					const viewport = p.getViewport({ scale: (w / base.width) * nitidez });
					canvas!.width = Math.floor(viewport.width);
					canvas!.height = Math.floor(viewport.height);
					tarefa = p.render({ canvas: canvas!, viewport });
					await tarefa.promise;
				} catch (e) {
					if ((e as Error)?.name !== 'RenderingCancelledException') feita = false;
				}
			}

			const observador = new IntersectionObserver(
				([entrada]) => {
					if (entrada?.isIntersecting) void desenhar();
				},
				{ root: rolagem, rootMargin: '800px 0px' }
			);
			observador.observe(el);

			return () => {
				observador.disconnect();
				tarefa?.cancel();
			};
		};
	}

	onMount(() => {
		let cancelado = false;
		let carregamento: { destroy: () => Promise<void> } | null = null;

		void (async () => {
			try {
				const pdfjs = await import('pdfjs-dist');
				pdfjs.GlobalWorkerOptions.workerSrc = workerUrl;
				const tarefa = pdfjs.getDocument({ url });
				carregamento = tarefa;
				const doc = await tarefa.promise;
				const lista: number[] = [];
				for (let n = 1; n <= doc.numPages; n++) {
					const vp = (await doc.getPage(n)).getViewport({ scale: 1 });
					lista.push(vp.height / vp.width);
				}
				if (cancelado) return;
				proporcoes = lista;
				pdf = doc;
				if (pagina && pagina <= lista.length) {
					await tick();
					document.getElementById(`${id}-p${pagina}`)?.scrollIntoView({ block: 'start' });
				}
			} catch {
				if (!cancelado)
					erro = 'Não foi possível mostrar o PDF aqui. Use "Baixar" para abrir o arquivo.';
			}
		})();

		return () => {
			cancelado = true;
			void carregamento?.destroy();
		};
	});
</script>

<div
	bind:this={rolagem}
	bind:clientWidth={larguraCaixa}
	class="h-full overflow-y-auto overscroll-contain bg-muted"
>
	{#if erro}
		<div class="p-4"><Aviso>{erro}</Aviso></div>
	{:else if !pdf}
		<Carregando tipo="skeleton" linhas={6} rotulo="Abrindo o PDF…" class="p-5" />
	{:else}
		<ol class="flex flex-col items-center gap-3 p-3" aria-label="Páginas de {titulo}">
			{#each proporcoes as proporcao, i (i)}
				<li
					id="{id}-p{i + 1}"
					class="scroll-mt-3 overflow-hidden rounded-tile border border-line bg-card shadow-card"
					style:width="{largura}px"
					style:height="{largura * proporcao}px"
					role="img"
					aria-label="Página {i + 1} de {proporcoes.length}"
					{@attach folha(i + 1)}
				>
					<canvas class="block size-full" aria-hidden="true"></canvas>
				</li>
			{/each}
		</ol>
	{/if}
</div>
