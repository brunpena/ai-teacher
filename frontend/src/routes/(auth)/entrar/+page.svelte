<script lang="ts">
	import CabecalhoAcesso from '#componentes/auth/cabecalho-acesso.svelte';
	import FormularioEntrarCodigo from '#componentes/auth/formulario-entrar-codigo.svelte';
	import MolduraAcesso from '#componentes/auth/moldura-acesso.svelte';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();
</script>

<svelte:head>
	<title>Entrar na disciplina · aivo</title>
</svelte:head>

<MolduraAcesso largura="larga">
	<CabecalhoAcesso
		titulo="Entre na sua disciplina"
		selo={data.escolaSlug ? `Escola: ${data.escolaSlug}` : null}
	>
		Use o código e a senha que o professor passou. Se ainda não tem conta, crie uma agora.
	</CabecalhoAcesso>

	<FormularioEntrarCodigo
		modo={data.modo}
		erro={form?.erro ?? null}
		erros={form?.erros ?? {}}
		valores={form?.valores ?? {}}
		senhaMinima={data.senhaMinima}
	/>

	{#snippet rodape()}
		<p class="text-ink-2">Professor ou administrador?</p>
		<a
			href="/login"
			class="inline-flex min-h-11 items-center rounded-full px-3 text-sm font-medium text-primary underline-offset-4 hover:underline focus-visible:ring-2 focus-visible:ring-primary focus-visible:outline-none"
		>
			Entre pelo login
		</a>
	{/snippet}
</MolduraAcesso>
