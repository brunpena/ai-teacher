<script lang="ts">
	import type { HTMLInputAttributes } from 'svelte/elements';
	import { classesControle, type DescricaoCampo } from './estilos-campo.ts';
	import Icone from './icone.svelte';
	import MolduraCampo from './moldura-campo.svelte';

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
</script>

<MolduraCampo {id} {rotulo} {dica} {erro} {descricaoExtra} class={classe}>
	{#snippet controle(d: DescricaoCampo)}
		<div class="relative">
			<input
				{id}
				type={tipoAtual}
				bind:value
				aria-invalid={d.invalido}
				aria-describedby={d.describedby}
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
	{/snippet}
</MolduraCampo>
