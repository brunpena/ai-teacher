<script lang="ts">
	import { cn } from '#lib/classes.ts';
	import { CAMINHOS, PREENCHIDOS, type NomeIcone } from './icones.ts';

	/**
	 * Ícone do aivo (docs/design/COMPONENTES.md, seção 4): SVG inline de um único `<path>`, sem
	 * requisição nem biblioteca. Decorativo por padrão (`aria-hidden`): o nome acessível fica no
	 * botão ou link que o envolve. Com `rotulo`, vira imagem com nome (ícone sozinho com sentido).
	 */
	let {
		nome,
		tamanho = 20,
		rotulo = null,
		class: classe = ''
	}: { nome: NomeIcone; tamanho?: number; rotulo?: string | null; class?: string } = $props();

	const preenchido = $derived(PREENCHIDOS.has(nome));
</script>

<svg
	aria-hidden={rotulo ? undefined : 'true'}
	role={rotulo ? 'img' : undefined}
	aria-label={rotulo ?? undefined}
	width={tamanho}
	height={tamanho}
	viewBox="0 0 24 24"
	fill={preenchido ? 'currentColor' : 'none'}
	stroke={preenchido ? 'none' : 'currentColor'}
	stroke-width="1.75"
	stroke-linecap="round"
	stroke-linejoin="round"
	class={cn('shrink-0', classe)}
>
	<path d={CAMINHOS[nome]} />
</svg>
