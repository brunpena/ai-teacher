<script lang="ts">
	import CabecalhoAcesso from '#componentes/auth/cabecalho-acesso.svelte';
	import ConviteIndisponivel from '#componentes/auth/convite-indisponivel.svelte';
	import FormularioConvite from '#componentes/auth/formulario-convite.svelte';
	import MolduraAcesso from '#componentes/auth/moldura-acesso.svelte';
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

<MolduraAcesso>
	{#if convite}
		<CabecalhoAcesso
			titulo={convite.conta_existente ? 'Você foi convidado de novo' : 'Você foi convidado!'}
			selo="{convite.escola.nome} · {PAPEIS[convite.papel]}"
		>
			{#if convite.conta_existente}
				Você já tem uma conta no aivo. Digite sua senha atual para entrar em
				<strong class="font-semibold text-ink">{convite.escola.nome}</strong>
				como {PAPEIS[convite.papel]}.
			{:else}
				<strong class="font-semibold text-ink">{convite.escola.nome}</strong> convidou você como {PAPEIS[
					convite.papel
				]}. Crie sua conta para começar.
			{/if}
		</CabecalhoAcesso>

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

	{#snippet rodape()}
		{#if convite}
			<p>Este convite vale até {validade}.</p>
		{:else}
			<p>Precisa de ajuda? Fale com a coordenação da sua escola.</p>
		{/if}
	{/snippet}
</MolduraAcesso>
