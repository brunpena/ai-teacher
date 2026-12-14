<script lang="ts">
	import ConviteIndisponivel from '#componentes/auth/convite-indisponivel.svelte';
	import FormularioConvite from '#componentes/auth/formulario-convite.svelte';
	import MarcaAivo from '#componentes/auth/marca-aivo.svelte';
	import PainelMarca from '#componentes/auth/painel-marca.svelte';
	import { AlternarTema } from '#componentes/ui/index.ts';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();

	const PAPEIS = { admin: 'administrador', professor: 'professor', aluno: 'aluno' } as const;
	const convite = $derived(data.convite);
	const validade = $derived(
		convite
			? new Intl.DateTimeFormat('pt-BR', { dateStyle: 'long', timeStyle: 'short' }).format(
					new Date(convite.expira_em)
				)
			: ''
	);
</script>

<svelte:head>
	<title>{convite ? 'Aceitar convite' : 'Convite indisponível'} · aivo</title>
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
					{#if convite}
						<span
							class="inline-flex rounded-full bg-primary-soft px-3 py-1 text-xs font-medium text-primary-soft-ink"
						>
							{convite.escola.nome} · {PAPEIS[convite.papel]}
						</span>

						<h1
							class="mt-4 font-display text-[30px] leading-tight font-bold tracking-[-0.02em] text-ink sm:text-[32px]"
						>
							{convite.conta_existente ? 'Você foi convidado de novo' : 'Você foi convidado!'}
						</h1>
						<p class="mt-1 mb-7 text-sm text-ink-2">
							{#if convite.conta_existente}
								Você já tem uma conta no aivo. Digite sua senha atual para entrar em
								<strong class="font-semibold text-ink">{convite.escola.nome}</strong>
								como {PAPEIS[convite.papel]}.
							{:else}
								<strong class="font-semibold text-ink">{convite.escola.nome}</strong> convidou você
								como {PAPEIS[convite.papel]}. Crie sua conta para começar.
							{/if}
						</p>

						<FormularioConvite
							email={convite.email}
							contaExistente={convite.conta_existente}
							erro={form?.erro ?? null}
							erros={form?.erros ?? {}}
							nome={form?.nome ?? ''}
							senhaMinima={data.senhaMinima}
						/>
					{:else if data.indisponivel}
						<ConviteIndisponivel
							titulo={data.indisponivel.titulo}
							descricao={data.indisponivel.descricao}
						/>
					{/if}
				</div>
			</div>

			<p class="text-center text-xs text-ink-3">
				{#if convite}
					Este convite vale até {validade}.
				{:else}
					Precisa de ajuda? Fale com a coordenação da sua escola.
				{/if}
			</p>
		</section>
	</div>
</main>
