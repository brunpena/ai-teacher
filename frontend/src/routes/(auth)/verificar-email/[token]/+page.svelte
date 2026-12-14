<script lang="ts">
	import { enhance } from '$app/forms';
	import MarcaAivo from '#componentes/auth/marca-aivo.svelte';
	import PainelMarca from '#componentes/auth/painel-marca.svelte';
	import { Aviso, AlternarTema, Botao, Icone } from '#componentes/ui/index.ts';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();
	let carregando = $state(false);
	const erro = $derived(form?.erro ?? data.erro);
</script>

<svelte:head>
	<title>Confirmar e-mail · aivo</title>
	<meta name="robots" content="noindex" />
	<!-- O token está na URL: não deixa o endereço vazar no cabeçalho Referer -->
	<meta name="referrer" content="no-referrer" />
</svelte:head>

<main class="min-h-dvh bg-canvas p-3 sm:p-4">
	<div
		class="grid min-h-[calc(100dvh-1.5rem)] gap-4 rounded-shell border border-line bg-surface p-3 sm:min-h-[calc(100dvh-2rem)] sm:p-4 lg:grid-cols-[1.05fr_1fr]"
	>
		<PainelMarca class="hidden lg:flex" />

		<section class="flex flex-col px-3 py-3 sm:px-6">
			<header class="flex items-center justify-between gap-4">
				<MarcaAivo tamanho={30} class="lg:invisible" />
				<AlternarTema />
			</header>

			<div class="flex flex-1 items-center justify-center py-10">
				<div
					class="w-full max-w-[420px] rounded-card border border-line bg-card p-6 shadow-card sm:p-8"
				>
					{#if data.confirmado}
						<span class="grid size-12 place-items-center rounded-tile bg-accent text-accent-ink">
							<Icone nome="check" tamanho={24} />
						</span>
						<h1
							class="mt-4 font-display text-[30px] leading-tight font-bold tracking-[-0.02em] text-ink sm:text-[32px]"
						>
							E-mail confirmado
						</h1>
						<p class="mt-1 mb-7 text-sm text-ink-2">{data.mensagem}</p>
						<Botao href={data.logado ? '/conta' : '/login'} variante="primario" seta larguraTotal>
							{data.logado ? 'Ir para Minha conta' : 'Entrar'}
						</Botao>
					{:else}
						<h1
							class="font-display text-[30px] leading-tight font-bold tracking-[-0.02em] text-ink sm:text-[32px]"
						>
							Não foi possível confirmar
						</h1>
						<p class="mt-1 mb-7 text-sm text-ink-2">
							Confira se o link é o mais recente que chegou no seu e-mail.
						</p>

						{#if erro}
							<Aviso class="mb-5">{erro}</Aviso>
						{/if}

						{#if form?.reenviado}
							<Aviso tipo="info" class="mb-5">
								Enviamos um novo link de confirmação para o seu e-mail.
							</Aviso>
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
									{carregando ? 'Enviando…' : 'Pedir um novo link'}
								</Botao>
							</form>
						{:else}
							<Botao href="/login" variante="secundario" larguraTotal>
								Entrar para pedir um novo link
							</Botao>
						{/if}
					{/if}
				</div>
			</div>

			<p class="text-center text-xs text-ink-3">
				Precisa de ajuda? Fale com a coordenação da sua escola.
			</p>
		</section>
	</div>
</main>
