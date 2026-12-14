<script lang="ts">
	import { enhance } from '$app/forms';
	import MarcaAivo from '#componentes/auth/marca-aivo.svelte';
	import PainelMarca from '#componentes/auth/painel-marca.svelte';
	import { Aviso, AlternarTema, Botao, Campo, Icone } from '#componentes/ui/index.ts';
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
					{#if sucesso}
						<span class="grid size-12 place-items-center rounded-tile bg-accent text-accent-ink">
							<Icone nome="check" tamanho={24} />
						</span>
						<h1
							class="mt-4 font-display text-[30px] leading-tight font-bold tracking-[-0.02em] text-ink sm:text-[32px]"
						>
							Senha alterada
						</h1>
						<p class="mt-1 mb-7 text-sm text-ink-2">{form?.mensagem}</p>
						<Botao href="/login" variante="primario" seta larguraTotal>
							Entrar com a senha nova
						</Botao>
					{:else if tokenInvalido}
						<h1
							class="font-display text-[30px] leading-tight font-bold tracking-[-0.02em] text-ink sm:text-[32px]"
						>
							Este link não funciona mais
						</h1>
						<p class="mt-1 mb-7 text-sm text-ink-2">{tokenInvalido}</p>
						<Botao href="/esqueci-senha" variante="primario" seta larguraTotal>
							Pedir um novo link
						</Botao>
					{:else}
						<h1
							class="font-display text-[30px] leading-tight font-bold tracking-[-0.02em] text-ink sm:text-[32px]"
						>
							Crie sua nova senha
						</h1>
						<p class="mt-1 mb-7 text-sm text-ink-2">
							Use uma senha que você não tenha usado antes. Ao salvar, as sessões abertas em outros
							aparelhos são encerradas.
						</p>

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
				</div>
			</div>

			<p class="text-center text-xs text-ink-3">
				Este link vale uma única vez. Se ele já venceu, peça outro em "Esqueci minha senha".
			</p>
		</section>
	</div>
</main>
