<script lang="ts">
	import { enhance } from '$app/forms';
	import MarcaAivo from '#componentes/auth/marca-aivo.svelte';
	import PainelMarca from '#componentes/auth/painel-marca.svelte';
	import { Aviso, AlternarTema, Botao, Campo } from '#componentes/ui/index.ts';
	import type { PageProps } from './$types';

	let { form }: PageProps = $props();
	let carregando = $state(false);
</script>

<svelte:head>
	<title>Esqueci minha senha · aivo</title>
	<meta name="robots" content="noindex" />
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
					<h1
						class="font-display text-[30px] leading-tight font-bold tracking-[-0.02em] text-ink sm:text-[32px]"
					>
						Esqueceu a senha?
					</h1>
					<p class="mt-1 mb-7 text-sm text-ink-2">
						Informe o e-mail da sua conta. Enviaremos um link para criar uma nova senha.
					</p>

					{#if form?.mensagem}
						<Aviso tipo="info" class="mb-5">{form.mensagem}</Aviso>
					{/if}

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
							id="email"
							name="email"
							rotulo="E-mail"
							type="email"
							value={form?.email ?? ''}
							autocomplete="email"
							inputmode="email"
							placeholder="voce@escola.edu.br"
							required
						/>

						<Botao type="submit" variante="primario" seta larguraTotal {carregando}>
							{carregando ? 'Enviando…' : 'Enviar link'}
						</Botao>
					</form>

					<div class="mt-6 flex justify-center">
						<Botao href="/login" variante="ghost">Voltar para o login</Botao>
					</div>
				</div>
			</div>

			<p class="text-center text-xs text-ink-3">
				Não recebeu o e-mail? Confira o spam ou aguarde alguns minutos antes de pedir de novo.
			</p>
		</section>
	</div>
</main>
