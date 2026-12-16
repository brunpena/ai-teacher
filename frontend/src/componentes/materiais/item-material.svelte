<script lang="ts">
	import { Badge, BotaoIcone, Icone } from '#componentes/ui/index.ts';
	import { formatarDataAbreviada, formatarTamanho } from '#lib/formatadores.ts';
	import { ROTULO_STATUS, ROTULO_TIPO, estaNoDestino, ORDEM_DESTINOS } from '#lib/materiais.ts';
	import type { Destino, Material } from '#tipos/materiais.ts';
	import DestinosMaterial from './destinos-material.svelte';

	/**
	 * Uma linha do acervo (UC-14, UC-25, RF-22): nome, tipo, tamanho, data, onde mais o arquivo
	 * aparece e, se ele está no tutor, o status do processamento. `atual` é a aba aberta.
	 */
	let {
		material,
		atual = 'tutor',
		onconfigurar,
		onremover
	}: {
		material: Material;
		atual?: Destino;
		onconfigurar?: (m: Material) => void;
		onremover: (m: Material) => void;
	} = $props();

	const variante = $derived(
		({ pendente: 'neutra', processando: 'primary', pronto: 'accent', erro: 'danger' } as const)[
			material.status
		]
	);
	const descricao = $derived(
		[
			ROTULO_TIPO[material.tipo],
			formatarTamanho(material.tamanho_bytes),
			formatarDataAbreviada(material.criado_em)
		].join(' · ')
	);
	// Mesmo critério do DestinosMaterial, para não deixar uma linha vazia no celular
	const temDestinos = $derived(
		ORDEM_DESTINOS.some((d) => d !== atual && estaNoDestino(material, d)) ||
			(material.em_provas_antigas && material.prova_visivel_aluno)
	);
	// Na aba do tutor o status é o assunto; nas outras, só importa se ainda está lendo ou falhou
	const mostrarStatus = $derived(
		material.no_tutor && (atual === 'tutor' || material.status !== 'pronto')
	);
</script>

<!--
	Mesma linha de 56px da LinhaLista, com um ajuste para o celular: os destinos e o status
	descem para baixo do título, e as ações ficam com alvo de toque de 44px.
-->
<li class="flex min-h-14 items-center gap-3 py-2">
	<span
		class="grid size-9 shrink-0 place-items-center self-start rounded-tile bg-muted text-ink-2 max-md:mt-0.5 md:self-center"
	>
		<Icone nome="documento" tamanho={18} />
	</span>
	<div class="min-w-0 flex-1">
		<p class="truncate text-sm font-medium text-ink" title={material.titulo}>{material.titulo}</p>
		<p class="truncate text-xs text-ink-2 tabular-nums">{descricao}</p>
		{#if material.no_tutor && material.status === 'erro' && material.erro}
			<p class="mt-1 flex items-start gap-1.5 text-xs text-ink">
				<Icone nome="alerta" tamanho={14} class="mt-px shrink-0 text-danger" />
				<span><span class="sr-only">Motivo do erro: </span>{material.erro}</span>
			</p>
		{/if}
		{#if mostrarStatus || temDestinos}
			<div class="mt-1.5 flex flex-wrap items-center gap-1.5 md:hidden">
				{#if mostrarStatus}{@render status()}{/if}
				<DestinosMaterial {material} {atual} />
			</div>
		{/if}
	</div>
	<div class="hidden shrink-0 items-center gap-2 md:flex">
		<DestinosMaterial {material} {atual} />
		{#if mostrarStatus}{@render status()}{/if}
	</div>
	<div class="flex shrink-0 items-center gap-1 md:gap-2">
		{#if onconfigurar}
			<BotaoIcone
				icone="configuracoes"
				rotulo="Onde {material.titulo} aparece"
				class="max-md:size-11"
				onclick={() => onconfigurar(material)}
			/>
		{/if}
		<BotaoIcone
			icone="fechar"
			rotulo="Remover {material.titulo}"
			class="max-md:size-11"
			onclick={() => onremover(material)}
		/>
	</div>
</li>

{#snippet status()}
	<Badge {variante}>
		{atual === 'tutor' ? '' : 'Tutor: '}{ROTULO_STATUS[material.status]}
	</Badge>
{/snippet}
