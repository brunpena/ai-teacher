<script lang="ts">
	import type { HTMLInputAttributes } from 'svelte/elements';
	import { CLASSE_DICA, CLASSE_ROTULO, classesControle, idsDescricao } from './estilos-campo.ts';
	import Icone from './icone.svelte';

	/**
	 * Campo de formulário: rótulo + input em `muted` com raio de tile (DESIGN.md, seção 5).
	 * Com `type="password"`, mostra o botão de ver/ocultar a senha (alvo de 44px).
	 * `dica` é o texto de ajuda abaixo; some quando há erro.
	 * O erro aparece em texto `ink` com ícone `danger` (o vermelho sozinho não passa AA em texto pequeno).
	 */
	let {
		id,
		rotulo,
		erro = null,
		dica = null,
		type = 'text',
		value = $bindable(''),
		class: classe = '',
		'aria-describedby': descricaoExtra = undefined,
		...resto
	}: Omit<HTMLInputAttributes, 'value'> & {
		id: string;
		rotulo: string;
		value?: string;
		erro?: string | null;
		dica?: string | null;
	} = $props();

	let senhaVisivel = $state(false);
	const ehSenha = $derived(type === 'password');
	const tipoAtual = $derived(ehSenha && senhaVisivel ? 'text' : type);
	const idErro = $derived(`${id}-erro`);
	const idDica = $derived(`${id}-dica`);
	const mostraDica = $derived(Boolean(dica) && !erro);
</script>

<div class={['flex flex-col gap-1.5', classe]}>
	<label for={id} class={CLASSE_ROTULO}>{rotulo}</label>
	<div class="relative">
		<input
			{id}
			type={tipoAtual}
			bind:value
			aria-invalid={erro ? true : undefined}
			aria-describedby={idsDescricao(descricaoExtra, mostraDica && idDica, erro && idErro)}
			class={['h-12 px-4', ...classesControle(Boolean(erro)), ehSenha && 'pr-14']}
			{...resto}
		/>
		{#if ehSenha}
			<button
				type="button"
				onclick={() => (senhaVisivel = !senhaVisivel)}
				aria-label={senhaVisivel ? 'Ocultar senha' : 'Mostrar senha'}
				aria-pressed={senhaVisivel}
				disabled={resto.disabled}
				class="absolute top-1/2 right-0.5 grid size-11 -translate-y-1/2 place-items-center rounded-full text-ink-2 transition-colors duration-150 ease-out hover:bg-line hover:text-ink focus-visible:ring-2 focus-visible:ring-primary focus-visible:outline-none disabled:pointer-events-none disabled:opacity-60"
			>
				<Icone nome={senhaVisivel ? 'olho-fechado' : 'olho'} tamanho={18} />
			</button>
		{/if}
	</div>
	{#if mostraDica}
		<p id={idDica} class={CLASSE_DICA}>{dica}</p>
	{/if}
	{#if erro}
		<p id={idErro} class="flex items-start gap-1.5 text-xs text-ink">
			<Icone nome="alerta" tamanho={14} class="mt-px shrink-0 text-danger" />
			{erro}
		</p>
	{/if}
</div>
