<script lang="ts">
	import { Badge, BotaoIcone, LinhaLista } from '#componentes/ui/index.ts';
	import { ROTULO_STATUS, ROTULO_TIPO, formatarData, formatarTamanho } from '#lib/materiais.ts';
	import type { Material } from '#tipos/materiais.ts';

	/** Uma linha da lista de materiais (UC-14, RF-22): nome, tipo, tamanho, data e status. */
	let { material, onremover }: { material: Material; onremover: (m: Material) => void } = $props();

	const variante = $derived(
		({ pendente: 'neutra', processando: 'primary', pronto: 'accent', erro: 'danger' } as const)[
			material.status
		]
	);
	const descricao = $derived(
		[
			ROTULO_TIPO[material.tipo],
			formatarTamanho(material.tamanho_bytes),
			formatarData(material.criado_em)
		].join(' · ')
	);
</script>

<LinhaLista titulo={material.titulo} {descricao} icone="documento">
	{#snippet fim()}
		<Badge {variante}>{ROTULO_STATUS[material.status]}</Badge>
		<BotaoIcone
			icone="fechar"
			rotulo="Remover {material.titulo}"
			onclick={() => onremover(material)}
		/>
	{/snippet}
</LinhaLista>
{#if material.status === 'erro' && material.erro}
	<li class="pb-3 pl-12 text-xs text-ink-2" aria-label="Motivo do erro">{material.erro}</li>
{/if}
