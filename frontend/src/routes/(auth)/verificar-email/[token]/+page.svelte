<script lang="ts">
	import { enhance } from '$app/forms';
	import CabecalhoAcesso from '#componentes/auth/cabecalho-acesso.svelte';
	import MolduraAcesso from '#componentes/auth/moldura-acesso.svelte';
	import { Aviso, Botao } from '#componentes/ui/index.ts';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();
	let carregando = $state(false);
	// Depois de reenviar, o erro do link antigo não ajuda mais: fica só a confirmação do envio
	const erro = $derived(form?.reenviado ? null : (form?.erro ?? data.erro));
</script>

<svelte:head>
	<title>Confirmar e-mail · aivo</title>
	<meta name="robots" content="noindex" />
	<!-- O token está na URL: não deixa o endereço vazar no cabeçalho Referer -->
	<meta name="referrer" content="no-referrer" />
</svelte:head>

<MolduraAcesso>
	{#if data.confirmado}
		<CabecalhoAcesso titulo="E-mail confirmado" icone="sucesso">{data.mensagem}</CabecalhoAcesso>
		<Botao href={data.logado ? '/conta' : '/login'} variante="primario" seta larguraTotal>
			{data.logado ? 'Ir para Minha conta' : 'Entrar'}
		</Botao>
	{:else}
		<CabecalhoAcesso titulo="Não foi possível confirmar">
			Confira se o link é o mais recente que chegou no seu e-mail.
		</CabecalhoAcesso>

		<div class="flex flex-col gap-5">
			{#if erro}
				<Aviso>{erro}</Aviso>
			{/if}

			{#if form?.reenviado}
				<Aviso tipo="info">Enviamos um novo link de confirmação para o seu e-mail.</Aviso>
			{/if}

			{#if data.logado}
				<form
					method="POST"
					action="?/reenviar"
					use:enhance={() => {
						carregando = true;
						return async ({ update }) => {
							await update({ reset: false });
							carregando = false;
						};
					}}
				>
					<Botao type="submit" variante="primario" seta larguraTotal {carregando}>
						{carregando ? 'Enviando…' : form?.reenviado ? 'Enviar de novo' : 'Pedir um novo link'}
					</Botao>
				</form>
			{:else}
				<Botao href="/login" variante="secundario" larguraTotal>
					Entrar para pedir um novo link
				</Botao>
			{/if}
		</div>
	{/if}

	{#snippet rodape()}
		<p>Precisa de ajuda? Fale com a coordenação da sua escola.</p>
	{/snippet}
</MolduraAcesso>
