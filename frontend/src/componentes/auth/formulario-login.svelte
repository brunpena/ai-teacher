<script lang="ts">
	import { enhance } from '$app/forms';
	import { Aviso, Botao, Campo } from '#componentes/ui/index.ts';

	/**
	 * Formulário de login (UC-02). Envia para a action da página, que fala com a API
	 * no servidor e grava os cookies httpOnly. Funciona também sem JavaScript.
	 */
	let {
		erro = null,
		email = '',
		voltar = null
	}: { erro?: string | null; email?: string; voltar?: string | null } = $props();

	let carregando = $state(false);
</script>

<form
	method="POST"
	class="flex flex-col gap-5"
	use:enhance={() => {
		carregando = true;
		return async ({ update }) => {
			await update({ reset: false });
			carregando = false;
		};
	}}
>
	{#if erro}
		<Aviso>{erro}</Aviso>
	{/if}

	<Campo
		id="email"
		name="email"
		rotulo="E-mail"
		type="email"
		value={email}
		autocomplete="email"
		inputmode="email"
		placeholder="voce@escola.edu.br"
		required
	/>
	<Campo
		id="senha"
		name="senha"
		rotulo="Senha"
		type="password"
		autocomplete="current-password"
		placeholder="Sua senha"
		required
	/>
	<div class="-mt-3 flex justify-end">
		<a
			href="/esqueci-senha"
			class="rounded-tile text-sm font-medium text-primary underline-offset-4 hover:underline focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none"
		>
			Esqueci minha senha
		</a>
	</div>

	{#if voltar}
		<input type="hidden" name="voltar" value={voltar} />
	{/if}

	<Botao type="submit" variante="primario" seta larguraTotal {carregando} class="mt-1">
		{carregando ? 'Entrando…' : 'Entrar'}
	</Botao>
</form>
