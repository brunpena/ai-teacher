<script lang="ts">
	import type { HTMLInputAttributes } from 'svelte/elements';
	import Icone from './icone.svelte';

	/**
	 * Campo de formulário: rótulo + input em `muted` com raio de tile (DESIGN.md, seção 5).
	 * Com `type="password"`, mostra o botão de ver/ocultar a senha.
	 * O erro aparece em texto `ink` com ícone `danger` (o vermelho sozinho não passa AA em texto pequeno).
	 */
	let {
		id,
		rotulo,
		erro = null,
		type = 'text',
		value = $bindable(''),
		class: classe = '',
		...resto
	}: Omit<HTMLInputAttributes, 'value'> & {
		id: string;
		rotulo: string;
		value?: string;
		erro?: string | null;
	} = $props();

	let senhaVisivel = $state(false);
	const ehSenha = $derived(type === 'password');
	const tipoAtual = $derived(ehSenha && senhaVisivel ? 'text' : type);
	const idErro = $derived(`${id}-erro`);
</script>

<div class={['flex flex-col gap-1.5', classe]}>
	<label for={id} class="text-sm font-medium text-ink">{rotulo}</label>
	<div class="relative">
		<input
			{id}
			type={tipoAtual}
			bind:value
			aria-invalid={erro ? true : undefined}
			aria-describedby={erro ? idErro : undefined}
			class={[
				'h-12 w-full rounded-tile border bg-muted px-4 text-[15px] text-ink placeholder:text-ink-3',
				'transition-colors duration-150 ease-out',
				'focus-visible:border-primary focus-visible:bg-card focus-visible:ring-2 focus-visible:ring-primary/25 focus-visible:outline-none',
				erro ? 'border-danger' : 'border-transparent',
				ehSenha && 'pr-12'
			]}
			{...resto}
		/>
		{#if ehSenha}
			<button
				type="button"
				onclick={() => (senhaVisivel = !senhaVisivel)}
				aria-label={senhaVisivel ? 'Ocultar senha' : 'Mostrar senha'}
				aria-pressed={senhaVisivel}
				class="absolute top-1/2 right-2 grid size-9 -translate-y-1/2 place-items-center rounded-full text-ink-2 transition-colors duration-150 ease-out hover:bg-line hover:text-ink focus-visible:ring-2 focus-visible:ring-primary focus-visible:outline-none"
			>
				<Icone nome={senhaVisivel ? 'olho-fechado' : 'olho'} tamanho={18} />
			</button>
		{/if}
	</div>
	{#if erro}
		<p id={idErro} class="flex items-center gap-1.5 text-xs text-ink">
			<Icone nome="alerta" tamanho={14} class="text-danger" />
			{erro}
		</p>
	{/if}
</div>
