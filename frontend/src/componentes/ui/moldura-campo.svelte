<script lang="ts">
	import type { Snippet } from 'svelte';
	import {
		CLASSE_DICA,
		CLASSE_ROTULO,
		idsDescricao,
		type DescricaoCampo
	} from './estilos-campo.ts';
	import MensagemErro from './mensagem-erro.svelte';

	/**
	 * Estrutura comum dos controles de formulário (Campo, AreaTexto, Selecao): rótulo em cima,
	 * o controle, a dica embaixo (some quando há erro) e o erro. O controle recebe os atributos
	 * de acessibilidade pelo parâmetro do snippet.
	 */
	let {
		id,
		rotulo = null,
		dica = null,
		erro = null,
		descricaoExtra = undefined,
		classeDica = '',
		class: classe = '',
		controle
	}: {
		id: string;
		/** Sem rótulo, quem chama desenha o seu (ex.: CaixaMarcacao, com o rótulo ao lado). */
		rotulo?: string | null;
		dica?: string | null;
		erro?: string | null;
		descricaoExtra?: string | null;
		classeDica?: string;
		class?: unknown;
		controle: Snippet<[DescricaoCampo]>;
	} = $props();

	const idErro = $derived(`${id}-erro`);
	const idDica = $derived(`${id}-dica`);
	const mostraDica = $derived(Boolean(dica) && !erro);
	const descricao = $derived<DescricaoCampo>({
		describedby: idsDescricao(descricaoExtra, mostraDica && idDica, erro && idErro),
		invalido: erro ? true : undefined
	});
</script>

<div class={['flex flex-col gap-1.5', classe]}>
	{#if rotulo}
		<label for={id} class={CLASSE_ROTULO}>{rotulo}</label>
	{/if}
	{@render controle(descricao)}
	{#if mostraDica}
		<p id={idDica} class={[CLASSE_DICA, classeDica]}>{dica}</p>
	{/if}
	{#if erro}
		<MensagemErro id={idErro}>{erro}</MensagemErro>
	{/if}
</div>
