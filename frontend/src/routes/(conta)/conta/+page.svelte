<script lang="ts">
	import { enhance } from '$app/forms';
	import BotaoSair from '#componentes/auth/botao-sair.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { Aviso, AlternarTema, Badge, Botao, Campo, Card, Modal } from '#componentes/ui/index.ts';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();

	let modalAberto = $state(false);
	let enviandoExclusao = $state(false);
	let enviandoReenvio = $state(false);

	const PAPEIS = { admin: 'Administrador', professor: 'Professor', aluno: 'Aluno' } as const;
	const conta = $derived(data.conta);
	const papel = $derived(
		conta?.papel
			? PAPEIS[conta.papel]
			: conta?.is_superadmin
				? 'Superadministrador'
				: 'Sem papel nesta escola'
	);
</script>

<svelte:head>
	<meta name="robots" content="noindex" />
</svelte:head>

<PageHeader titulo="Minha conta" subtitulo="Seus dados, o tema da tela e a sua sessão." />

{#if data.erro}
	<div class="flex flex-col items-start gap-4">
		<Aviso class="w-full">{data.erro}</Aviso>
		<Botao href="/conta" variante="secundario">Tentar de novo</Botao>
	</div>
{:else if conta}
	<div class="grid gap-4 md:gap-5 lg:grid-cols-2">
		<Card class="flex min-w-0 flex-col gap-5">
			<h2 class="font-display text-xl font-bold tracking-[-0.02em] text-ink">Seus dados</h2>
			<dl class="grid gap-4 text-sm">
				<div>
					<dt class="text-ink-3">Nome</dt>
					<dd class="mt-0.5 font-medium [overflow-wrap:anywhere] text-ink">{conta.usuario.nome}</dd>
				</div>
				<div>
					<dt class="text-ink-3">E-mail</dt>
					<dd class="mt-0.5 flex flex-wrap items-center gap-2 font-medium text-ink">
						<span class="min-w-0 [overflow-wrap:anywhere]">{conta.usuario.email}</span>
						{#if conta.usuario.email_verificado}
							<Badge variante="accent">E-mail confirmado</Badge>
						{:else}
							<Badge variante="neutra">E-mail não confirmado</Badge>
						{/if}
					</dd>
				</div>
				<div>
					<dt class="text-ink-3">Papel</dt>
					<dd class="mt-0.5 font-medium text-ink">{papel}</dd>
				</div>
				<div>
					<dt class="text-ink-3">Escola</dt>
					<dd class="mt-0.5 font-medium [overflow-wrap:anywhere] text-ink">
						{conta.escola?.nome ?? 'Painel da plataforma'}
					</dd>
				</div>
			</dl>

			{#if !conta.usuario.email_verificado}
				<form
					method="POST"
					action="?/reenviar"
					class="flex flex-col gap-3"
					use:enhance={() => {
						enviandoReenvio = true;
						return async ({ update }) => {
							await update({ reset: false });
							enviandoReenvio = false;
						};
					}}
				>
					{#if form?.erroReenvio}
						<Aviso>{form.erroReenvio}</Aviso>
					{/if}
					{#if form?.reenviado}
						<Aviso tipo="info">Enviamos um novo link de confirmação para o seu e-mail.</Aviso>
					{/if}
					<div>
						<Botao
							type="submit"
							variante="secundario"
							carregando={enviandoReenvio}
							class="max-sm:w-full"
						>
							{enviandoReenvio ? 'Enviando…' : 'Reenviar e-mail de confirmação'}
						</Botao>
					</div>
				</form>
			{/if}
		</Card>

		<div class="flex min-w-0 flex-col gap-4 md:gap-5">
			<Card class="flex flex-col gap-4">
				<h2 class="font-display text-xl font-bold tracking-[-0.02em] text-ink">
					Preferências e sessão
				</h2>
				<div class="flex flex-wrap items-center justify-between gap-3">
					<span class="text-sm text-ink-2">Tema da tela</span>
					<AlternarTema />
				</div>
				<div class="flex flex-wrap items-center justify-between gap-3">
					<span class="text-sm text-ink-2">Encerrar a sessão neste aparelho</span>
					<BotaoSair />
				</div>
			</Card>

			<Card class="flex flex-col gap-4">
				<h2 class="font-display text-xl font-bold tracking-[-0.02em] text-ink">
					Excluir minha conta
				</h2>
				<p class="text-sm text-ink-2">
					Apaga suas conversas com os tutores, suas matrículas e seus vínculos com as escolas. Essa
					ação não pode ser desfeita.
				</p>
				<div>
					<Botao variante="secundario" onclick={() => (modalAberto = true)} class="max-sm:w-full">
						Excluir minha conta
					</Botao>
				</div>
			</Card>
		</div>
	</div>

	<Modal
		bind:aberto={modalAberto}
		titulo="Excluir sua conta?"
		descricao="Você vai perder o acesso a todas as escolas e disciplinas."
	>
		<form
			method="POST"
			action="?/excluir"
			class="flex flex-col gap-5"
			use:enhance={() => {
				enviandoExclusao = true;
				return async ({ update }) => {
					await update({ reset: false });
					enviandoExclusao = false;
				};
			}}
		>
			<Aviso>
				Serão apagados: suas conversas com o tutor, suas matrículas e seus vínculos com as escolas.
				Todas as sessões abertas serão encerradas. Os materiais e as disciplinas que você criou como
				professor ou admin continuam na escola. Se você for o único admin de uma escola, passe a
				administração para outra pessoa antes de excluir.
			</Aviso>

			{#if form?.erro}
				<Aviso>{form.erro}</Aviso>
			{/if}

			<Campo
				id="senha-exclusao"
				name="senha"
				rotulo="Confirme com a sua senha atual"
				type="password"
				autocomplete="current-password"
				placeholder="Sua senha"
				erro={form?.erros?.senha ?? null}
				required
			/>

			<div class="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
				<Botao variante="ghost" onclick={() => (modalAberto = false)} class="max-sm:w-full">
					Cancelar
				</Botao>
				<Botao type="submit" variante="perigo" carregando={enviandoExclusao} class="max-sm:w-full">
					{enviandoExclusao ? 'Excluindo…' : 'Excluir conta'}
				</Botao>
			</div>
		</form>
	</Modal>
{/if}
