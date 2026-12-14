<script lang="ts">
	import FormularioLogin from '#componentes/auth/formulario-login.svelte';
	import MarcaAivo from '#componentes/auth/marca-aivo.svelte';
	import PainelMarca from '#componentes/auth/painel-marca.svelte';
	import { AlternarTema } from '#componentes/ui/index.ts';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();
</script>

<svelte:head>
	<title>Entrar · aivo</title>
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
					{#if data.escolaSlug}
						<span
							class="inline-flex rounded-full bg-primary-soft px-3 py-1 text-xs font-medium text-primary-soft-ink"
						>
							Escola: {data.escolaSlug}
						</span>
					{:else}
						<span
							class="inline-flex rounded-full bg-muted px-3 py-1 text-xs font-medium text-ink-2"
						>
							Painel da plataforma
						</span>
					{/if}

					<h1
						class="mt-4 font-display text-[30px] leading-tight font-bold tracking-[-0.02em] text-ink sm:text-[32px]"
					>
						Olá! Que bom te ver.
					</h1>
					<p class="mt-1 mb-7 text-sm text-ink-2">
						Entre com o e-mail e a senha da sua conta na escola.
					</p>

					<FormularioLogin
						erro={form?.erro ?? null}
						email={form?.email ?? ''}
						voltar={data.voltar}
					/>
				</div>
			</div>

			<p class="text-center text-xs text-ink-3">
				Não tem conta? Peça o convite à sua escola.
				<a
					href="/entrar"
					class="font-medium text-primary underline-offset-2 hover:underline focus-visible:ring-2 focus-visible:ring-primary focus-visible:outline-none"
				>
					Tem um código de disciplina?
				</a>
			</p>
		</section>
	</div>
</main>
