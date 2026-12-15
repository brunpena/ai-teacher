<script lang="ts">
	import { enhance } from '$app/forms';
	import CabecalhoAcesso from '#componentes/auth/cabecalho-acesso.svelte';
	import MolduraAcesso from '#componentes/auth/moldura-acesso.svelte';
	import { Aviso, Botao, Campo } from '#componentes/ui/index.ts';
	import type { PageProps } from './$types';

	let { form }: PageProps = $props();
	let carregando = $state(false);
</script>

<svelte:head>
	<title>Esqueci minha senha · aivo</title>
	<meta name="robots" content="noindex" />
</svelte:head>

<MolduraAcesso>
	<CabecalhoAcesso titulo="Esqueceu a senha?">
		Informe o e-mail da sua conta. Enviaremos um link para criar uma nova senha.
	</CabecalhoAcesso>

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
		{#if form?.mensagem}
			<Aviso tipo="info">{form.mensagem}</Aviso>
		{/if}
		{#if form?.erro}
			<Aviso>{form.erro}</Aviso>
		{/if}

		<Campo
			id="email"
			name="email"
			rotulo="E-mail"
			type="email"
			value={form?.email ?? ''}
			autocomplete="email"
			inputmode="email"
			autocapitalize="none"
			spellcheck={false}
			placeholder="voce@escola.edu.br"
			required
		/>

		<Botao type="submit" variante="primario" seta larguraTotal {carregando}>
			{carregando ? 'Enviando…' : form?.mensagem ? 'Enviar de novo' : 'Enviar link'}
		</Botao>
	</form>

	<div class="mt-4 flex justify-center">
		<Botao href="/login" variante="ghost">Voltar para o login</Botao>
	</div>

	{#snippet rodape()}
		<p>Não recebeu o e-mail? Confira o spam ou aguarde alguns minutos antes de pedir de novo.</p>
	{/snippet}
</MolduraAcesso>
