<script lang="ts">
	import { Badge } from '#componentes/ui/index.ts';
	import { DESTINOS, ORDEM_DESTINOS, estaNoDestino } from '#lib/materiais.ts';
	import type { Destino, Destinos } from '#tipos/materiais.ts';

	/**
	 * Onde o arquivo aparece no acervo (UC-25), em pílulas. A aba aberta (`atual`) fica de
	 * fora: a linha já está nela. "Tutor" usa `primary-soft` porque muda as respostas.
	 */
	let { material, atual = null }: { material: Destinos; atual?: Destino | null } = $props();

	const outros = $derived(ORDEM_DESTINOS.filter((d) => d !== atual && estaNoDestino(material, d)));
	const ROTULO_CURTO: Record<Destino, string> = {
		tutor: 'Tutor',
		listas: 'Listas',
		acompanhamento: 'Acompanhamento',
		provas_antigas: 'Provas antigas'
	};
</script>

{#if outros.length || (material.em_provas_antigas && material.prova_visivel_aluno)}
	<span class="flex flex-wrap items-center gap-1.5" aria-label="Também aparece em">
		{#each outros as destino (destino)}
			<Badge variante={destino === 'tutor' ? 'primary' : 'neutra'}>
				<span class="sr-only">{DESTINOS[destino].rotulo}</span>
				<span aria-hidden="true">{ROTULO_CURTO[destino]}</span>
			</Badge>
		{/each}
		{#if material.em_provas_antigas && material.prova_visivel_aluno}
			<Badge>Visível aos alunos</Badge>
		{/if}
	</span>
{/if}
