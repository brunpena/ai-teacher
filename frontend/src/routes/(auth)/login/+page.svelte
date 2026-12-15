<script lang="ts">
	import CabecalhoAcesso from '#componentes/auth/cabecalho-acesso.svelte';
	import FormularioLogin from '#componentes/auth/formulario-login.svelte';
	import MolduraAcesso from '#componentes/auth/moldura-acesso.svelte';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();
</script>

<svelte:head>
	<title>Entrar · aivo</title>
</svelte:head>

<MolduraAcesso>
	<CabecalhoAcesso
		titulo="Olá! Que bom te ver."
		selo={data.escolaSlug ? `Escola: ${data.escolaSlug}` : 'Painel da plataforma'}
		tomSelo={data.escolaSlug ? 'primary' : 'neutra'}
	>
		Entre com o e-mail e a senha da sua conta na escola.
	</CabecalhoAcesso>

	<FormularioLogin erro={form?.erro ?? null} email={form?.email ?? ''} voltar={data.voltar} />

	{#snippet rodape()}
		<p class="text-ink-2">Não tem conta? Peça o convite à sua escola.</p>
		<a
			href="/entrar"
			class="inline-flex min-h-11 items-center rounded-full px-3 text-sm font-medium text-primary underline-offset-4 hover:underline focus-visible:ring-2 focus-visible:ring-primary focus-visible:outline-none"
		>
			Tem um código de disciplina?
		</a>
	{/snippet}
</MolduraAcesso>
