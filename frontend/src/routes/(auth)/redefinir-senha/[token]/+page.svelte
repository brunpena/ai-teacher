<script lang="ts">
	import { enhance } from '$app/forms';
	import CabecalhoAcesso from '#componentes/auth/cabecalho-acesso.svelte';
	import MolduraAcesso from '#componentes/auth/moldura-acesso.svelte';
	import { Aviso, Botao, Campo } from '#componentes/ui/index.ts';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();
	let carregando = $state(false);
	const sucesso = $derived(form?.sucesso === true);
	const tokenInvalido = $derived(form?.tokenErro ?? null);
	const errosCampo: { senha: string | null; confirmacao: string | null } = $derived({
		senha: (form?.erros as { senha?: string } | undefined)?.senha ?? null,
		confirmacao: (form?.erros as { confirmacao?: string } | undefined)?.confirmacao ?? null
	});
</script>

<svelte:head>
	<title>Criar nova senha · aivo</title>
	<meta name="robots" content="noindex" />
	<!-- O token está na URL: não deixa o endereço vazar no cabeçalho Referer -->
	<meta name="referrer" content="no-referrer" />
</svelte:head>

<MolduraAcesso>
	{#if sucesso}
		<div role="status">
			<CabecalhoAcesso titulo="Senha alterada" icone="sucesso">{form?.mensagem}</CabecalhoAcesso>
		</div>
		<Botao href="/login" variante="primario" seta larguraTotal>Entrar com a senha nova</Botao>
	{:else if tokenInvalido}
		<CabecalhoAcesso titulo="Este link não funciona mais">{tokenInvalido}</CabecalhoAcesso>
		<Botao href="/esqueci-senha" variante="primario" seta larguraTotal>Pedir um novo link</Botao>
	{:else}
		<CabecalhoAcesso titulo="Crie sua nova senha">
			Use uma senha que você não tenha usado antes. Ao salvar, as sessões abertas em outros
			aparelhos são encerradas.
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
			{#if form?.erro}
				<Aviso>{form.erro}</Aviso>
			{/if}

			<Campo
				id="senha"
				name="senha"
				rotulo="Nova senha"
				type="password"
				autocomplete="new-password"
				placeholder="Mínimo de {data.senhaMinima} caracteres"
				erro={errosCampo.senha}
				dica="Use pelo menos {data.senhaMinima} caracteres."
				required
			/>
			<Campo
				id="confirmacao"
				name="confirmacao"
				rotulo="Confirme a nova senha"
				type="password"
				autocomplete="new-password"
				placeholder="Repita a senha"
				erro={errosCampo.confirmacao}
				required
			/>

			<Botao type="submit" variante="primario" seta larguraTotal {carregando}>
				{carregando ? 'Salvando…' : 'Salvar nova senha'}
			</Botao>
		</form>
	{/if}

	{#snippet rodape()}
		{#if !sucesso}
			<p>Este link vale uma única vez. Se ele já venceu, peça outro em "Esqueci minha senha".</p>
		{/if}
	{/snippet}
</MolduraAcesso>
