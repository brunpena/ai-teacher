<script lang="ts">
	import type { EstadoAvatar } from '#tipos/index.ts';

	/**
	 * Avatar do tutor: um livro (DESIGN.md, seção 7.2).
	 * - `inativo`: livro fechado, esperando a pergunta ou com a resposta já entregue.
	 * - `processando`: livro aberto com brilho, faíscas pulsando e um anel girando em volta,
	 *   enquanto o tutor busca no material e ainda não escreveu nada.
	 * - `respondendo`: livro aberto com brilho, enquanto o texto da resposta chega.
	 *
	 * A troca entre fechado e aberto anima: a capa gira na lombada e o livro aberto cresce
	 * (abertura); no fechamento a ordem se inverte. O estado inicial aparece sem animação.
	 * Sem animação com `prefers-reduced-motion`. Decorativo por padrão; com `rotulo` vira imagem
	 * com nome acessível.
	 */
	let {
		estado = 'inativo',
		tamanho = 32,
		rotulo,
		class: classe = ''
	}: {
		estado?: EstadoAvatar;
		tamanho?: number;
		rotulo?: string;
		class?: string;
	} = $props();

	const id = $props.id();
	const aberto = $derived(estado !== 'inativo');

	/** Estrela de quatro pontas da marca (o ✦ do símbolo aivo), centrada em (cx, cy). */
	function estrela(cx: number, cy: number, r: number): string {
		const a = r * 0.45;
		const b = r * 0.55;
		return [
			`M${cx} ${cy - r}`,
			`C${cx} ${cy - b} ${cx + a} ${cy} ${cx + r} ${cy}`,
			`C${cx + a} ${cy} ${cx} ${cy + b} ${cx} ${cy + r}`,
			`C${cx} ${cy + b} ${cx - a} ${cy} ${cx - r} ${cy}`,
			`C${cx - a} ${cy} ${cx} ${cy - b} ${cx} ${cy - r}Z`
		].join('');
	}
</script>

<svg
	viewBox="0 0 64 64"
	width={tamanho}
	height={tamanho}
	class={['livro shrink-0 overflow-visible', classe]}
	class:aberto
	class:processando={estado === 'processando'}
	data-estado={estado}
	role={rotulo ? 'img' : undefined}
	aria-label={rotulo}
	aria-hidden={rotulo ? undefined : 'true'}
>
	<defs>
		<filter id="{id}-brilho" x="-50%" y="-50%" width="200%" height="200%">
			<feGaussianBlur stdDeviation="5" />
		</filter>
	</defs>

	<!-- Livro fechado -->
	<g class="fechado">
		<rect class="lombada" x="15" y="11" width="38" height="46" rx="7" />
		<rect class="pagina" x="13" y="9" width="37" height="44" rx="5" />
		<g class="capa">
			<rect class="cor-capa" x="9" y="5" width="37" height="45" rx="6" />
			<rect class="reflexo" x="9" y="5" width="6" height="45" rx="3" />
			<path class="cor-estrela" d={estrela(27.5, 27.5, 9)} />
		</g>
	</g>

	<!-- Livro aberto -->
	<g class="aberto-livro">
		<ellipse class="halo" cx="32" cy="34" rx="24" ry="18" filter="url(#{id}-brilho)" />
		<path class="anel anel-atras" d="M1 46A31 10 0 0 1 63 46" />
		<g class="corpo">
			<path
				class="cor-capa"
				d="M4 20Q4 17 7 17H57Q60 17 60 20V51Q60 54 57 54H39Q35 54 32 57Q29 54 25 54H7Q4 54 4 51Z"
			/>
			<path class="borda-pagina" d="M32 53C25 49 15 48.5 7.5 51V16C15 13.5 25 14 32 18.5Z" />
			<path class="borda-pagina" d="M32 53C39 49 49 48.5 56.5 51V16C49 13.5 39 14 32 18.5Z" />
			<path class="pagina" d="M32 50.5C25 46.5 15 46 8 48.5V13.5C15 11 25 11.5 32 16Z" />
			<path class="pagina" d="M32 50.5C39 46.5 49 46 56 48.5V13.5C49 11 39 11.5 32 16Z" />
			<path class="dobra" d="M32 16V50.5" />
			<path class="cor-capa" d={estrela(44, 30, 6.5)} />
		</g>
		<path class="anel anel-frente" d="M63 46A31 10 0 0 1 1 46" />
		<g class="faiscas">
			<path d="M50 7.5L52.5 2.5" />
			<path d="M54.5 10L59 6.5" />
			<path d="M56.5 14L61.5 13" />
		</g>
	</g>
</svg>

<style>
	.livro * {
		transform-box: view-box;
	}

	.cor-capa {
		fill: var(--livro-capa);
	}
	.lombada {
		fill: var(--livro-lombada);
	}
	.pagina {
		fill: var(--livro-pagina);
		stroke: var(--livro-pagina-borda);
		stroke-width: 0.8;
	}
	.borda-pagina {
		fill: var(--livro-pagina-borda);
	}
	.reflexo {
		fill: var(--livro-pagina);
		opacity: 0.14;
	}
	.cor-estrela {
		fill: var(--livro-estrela);
	}
	.dobra {
		fill: none;
		stroke: var(--livro-pagina-borda);
		stroke-width: 1.2;
	}
	.halo {
		fill: var(--livro-brilho);
		opacity: 0.5;
	}
	.faiscas path {
		fill: none;
		stroke: var(--livro-brilho);
		stroke-width: 2.6;
		stroke-linecap: round;
	}
	.anel {
		fill: none;
		stroke: var(--livro-brilho);
		stroke-width: 2;
		stroke-linecap: round;
		stroke-dasharray: 14 8;
		opacity: 0;
		transition: opacity 200ms ease-out;
	}

	/* Fechamento (volta ao inativo): o livro aberto encolhe, depois a capa volta. */
	.fechado {
		transition: opacity 120ms ease-out 140ms;
	}
	.capa {
		transform-origin: 9px 27px;
		transition: transform 220ms cubic-bezier(0.32, 0.72, 0, 1) 200ms;
	}
	.aberto-livro {
		opacity: 0;
		transform: scale(0.55, 0.75);
		transform-origin: 32px 56px;
		transition:
			opacity 160ms ease-in,
			transform 220ms ease-in;
	}

	/* Abertura: a capa gira na lombada, depois o livro aberto cresce. */
	.aberto .capa {
		transform: scaleX(0);
		transition: transform 200ms ease-in;
	}
	.aberto .fechado {
		opacity: 0;
		transition-delay: 170ms;
	}
	.aberto .aberto-livro {
		opacity: 1;
		transform: none;
		transition:
			opacity 160ms ease-out 170ms,
			transform 300ms cubic-bezier(0.32, 0.72, 0, 1) 170ms;
	}

	/* Processando: anel girando, faíscas pulsando e o livro flutuando. */
	.processando .anel-atras {
		opacity: 0.45;
	}
	.processando .anel-frente {
		opacity: 1;
	}
	.processando .anel {
		animation: anel-girar 1.4s linear infinite;
	}
	.processando .faiscas {
		animation: faiscas-pulsar 1.2s ease-in-out infinite;
	}
	.processando .corpo {
		animation: livro-flutuar 1.8s ease-in-out infinite;
	}

	@keyframes anel-girar {
		to {
			stroke-dashoffset: -44;
		}
	}
	@keyframes faiscas-pulsar {
		50% {
			opacity: 0.35;
		}
	}
	@keyframes livro-flutuar {
		50% {
			transform: translateY(-1.5px);
		}
	}

	@media (prefers-reduced-motion: reduce) {
		.livro *,
		.processando .anel,
		.processando .faiscas,
		.processando .corpo {
			animation: none;
			transition: none;
		}
	}
</style>
