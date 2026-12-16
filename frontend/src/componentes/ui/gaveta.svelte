<script lang="ts">
	import { untrack, type Snippet } from 'svelte';
	import { cn } from '#lib/classes.ts';
	import BotaoIcone from './botao-icone.svelte';

	/**
	 * Gaveta lateral sobre o `<dialog>` nativo (docs/design/MOBILE.md, seção 3): foco preso,
	 * Esc e o voltar do Android fecham, fundo inerte. Entra deslizando pela esquerda e fecha
	 * com animação, pelo ✕, tocando no fundo ou arrastando para a esquerda. Use `bind:aberta`.
	 * - `titulo`: vira o cabeçalho; `cabecalho` troca o título por outro conteúdo (ex.: a marca).
	 * - `aoabrir`: chamado a cada abertura, antes de a gaveta aparecer.
	 */
	let {
		aberta = $bindable(false),
		titulo,
		cabecalho,
		rotuloFechar = 'Fechar',
		aoabrir,
		id,
		class: classe = '',
		children
	}: {
		aberta?: boolean;
		titulo: string;
		cabecalho?: Snippet;
		rotuloFechar?: string;
		aoabrir?: () => void;
		id?: string;
		class?: string;
		children: Snippet;
	} = $props();

	let dialogo = $state<HTMLDialogElement>();
	const uid = $props.id();
	let fechando = $state(false);
	/** Deslocamento do arrasto em px (≤ 0). */
	let arrasto = $state(0);
	let arrastando = $state(false);
	let toqueInicio = { x: 0, y: 0, t: 0, horizontal: null as boolean | null };

	$effect(() => {
		if (!dialogo) return;
		if (aberta && !dialogo.open) {
			fechando = false;
			arrasto = 0;
			untrack(() => aoabrir?.());
			dialogo.showModal();
		} else if (aberta && dialogo.open && untrack(() => fechando)) {
			// Reaberta no meio da animação de fechar: cancela o fechamento
			fechando = false;
		} else if (!aberta && dialogo.open) {
			fechando = true;
			// Garantia caso o animationend não chegue (aba em segundo plano, por exemplo)
			const alvo = dialogo;
			const reserva = setTimeout(() => alvo.open && alvo.close(), 400);
			return () => clearTimeout(reserva);
		}
	});

	function aoTerminarAnimacao(evento: AnimationEvent) {
		if (evento.animationName === 'gaveta-sair' && dialogo?.open) dialogo.close();
	}

	function aoFechar() {
		fechando = false;
		arrasto = 0;
		aberta = false;
	}

	function aoCancelar(evento: Event) {
		// Esc e o voltar do Android: fecha com a animação
		evento.preventDefault();
		aberta = false;
	}

	function cliqueNoFundo(evento: MouseEvent) {
		if (evento.target === dialogo) aberta = false;
	}

	function aoTocar(evento: TouchEvent) {
		const toque = evento.touches[0];
		toqueInicio = { x: toque.clientX, y: toque.clientY, t: evento.timeStamp, horizontal: null };
	}

	function aoArrastar(evento: TouchEvent) {
		const toque = evento.touches[0];
		const dx = toque.clientX - toqueInicio.x;
		const dy = toque.clientY - toqueInicio.y;
		// Decide a direção no primeiro movimento: rolagem vertical da lista não arrasta a gaveta
		if (toqueInicio.horizontal === null && Math.abs(dx) + Math.abs(dy) > 8) {
			toqueInicio.horizontal = Math.abs(dx) > Math.abs(dy);
		}
		if (!toqueInicio.horizontal) return;
		arrastando = true;
		arrasto = Math.min(0, dx);
	}

	function aoSoltar(evento: TouchEvent) {
		if (!arrastando) return;
		arrastando = false;
		const largura = dialogo?.offsetWidth ?? 320;
		const velocidade = arrasto / Math.max(1, evento.timeStamp - toqueInicio.t);
		if (arrasto < -largura * 0.4 || velocidade < -0.5) aberta = false;
		else arrasto = 0;
	}
</script>

<!-- O Esc e o foco preso são do <dialog>; o clique no fundo e o arrasto são atalhos a mais. -->
<dialog
	bind:this={dialogo}
	{id}
	aria-labelledby={cabecalho ? undefined : `${uid}-titulo`}
	aria-label={cabecalho ? titulo : undefined}
	onclose={aoFechar}
	oncancel={aoCancelar}
	onclick={cliqueNoFundo}
	onanimationend={aoTerminarAnimacao}
	ontouchstart={aoTocar}
	ontouchmove={aoArrastar}
	ontouchend={aoSoltar}
	ontouchcancel={aoSoltar}
	style:transform={arrasto ? `translateX(${arrasto}px)` : undefined}
	class={cn(
		'gaveta m-0 h-dvh max-h-dvh w-[min(85vw,20rem)] max-w-none rounded-r-card border-r border-line bg-card-raised p-0 text-ink shadow-card-hover',
		'backdrop:bg-ink/40 backdrop:backdrop-blur-[2px]',
		fechando && 'fechando',
		!arrastando && !fechando && 'transition-transform duration-200 ease-out',
		classe
	)}
>
	<div
		class="flex h-full flex-col gap-4 px-4 pt-[calc(env(safe-area-inset-top)+1rem)] pb-[calc(env(safe-area-inset-bottom)+1rem)]"
	>
		<header class="flex items-center justify-between gap-3 px-1">
			{#if cabecalho}
				{@render cabecalho()}
			{:else}
				<h2 id="{uid}-titulo" class="font-display text-lg font-bold tracking-[-0.01em]">
					{titulo}
				</h2>
			{/if}
			<BotaoIcone
				icone="fechar"
				rotulo={rotuloFechar}
				class="size-11"
				onclick={() => (aberta = false)}
			/>
		</header>
		{@render children()}
	</div>
</dialog>
