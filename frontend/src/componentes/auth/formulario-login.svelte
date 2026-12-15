<script lang="ts">
	import { enhance } from '$app/forms';
	import { Aviso, Botao, Campo } from '#componentes/ui/index.ts';

	/**
	 * Formulário de login (UC-02). Envia para a action da página, que fala com a API
	 * no servidor e grava os cookies httpOnly. Funciona também sem JavaScript.
	 * Os ids levam um prefixo único para o componente poder aparecer duas vezes na rota /design.
	 */
	let {
		erro = null,
		email = '',
		voltar = null
	}: { erro?: string | null; email?: string; voltar?: string | null } = $props();

	const uid = $props.id();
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
		id="{uid}-email"
		name="email"
		rotulo="E-mail"
		type="email"
		value={email}
		autocomplete="username"
		inputmode="email"
		autocapitalize="none"
		spellcheck={false}
		placeholder="voce@escola.edu.br"
		required
	/>
	<div class="flex flex-col gap-1">
		<Campo
			id="{uid}-senha"
			name="senha"
			rotulo="Senha"
			type="password"
			autocomplete="current-password"
			placeholder="Sua senha"
			required
		/>
		<a
			href="/esqueci-senha"
			class="-mr-2 inline-flex min-h-11 items-center self-end rounded-full px-2 text-sm font-medium text-primary underline-offset-4 hover:underline focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none"
		>
			Esqueci minha senha
		</a>
	</div>

	{#if voltar}
		<input type="hidden" name="voltar" value={voltar} />
	{/if}

	<Botao type="submit" variante="primario" seta larguraTotal {carregando}>
		{carregando ? 'Entrando…' : 'Entrar'}
	</Botao>
</form>
