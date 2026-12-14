<script lang="ts">
	import { enhance } from '$app/forms';
	import { Aviso, Botao, CaixaMarcacao, Campo } from '#componentes/ui/index.ts';

	/**
	 * Formulário de aceite de convite (UC-01). Conta nova pede nome, senha e aceite do termo;
	 * conta existente pede só a senha atual. Quem valida de verdade é a API: a dica de 8
	 * caracteres e os `required` aqui são só ajuda. Funciona também sem JavaScript.
	 */
	let {
		email,
		contaExistente,
		erro = null,
		erros = {},
		nome = '',
		senhaMinima = 8
	}: {
		email: string;
		contaExistente: boolean;
		/** Erro geral, mostrado no topo. */
		erro?: string | null;
		/** Erros por campo, mostrados junto ao campo. */
		erros?: { nome?: string; senha?: string; termos?: string };
		nome?: string;
		senhaMinima?: number;
	} = $props();

	let carregando = $state(false);
</script>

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
	{#if erro}
		<Aviso>{erro}</Aviso>
	{/if}

	<Campo
		id="email"
		rotulo="E-mail do convite"
		type="email"
		value={email}
		readonly
		autocomplete="username"
		class="[&_input]:cursor-default [&_input]:text-ink-2"
	/>

	{#if !contaExistente}
		<Campo
			id="nome"
			name="nome"
			rotulo="Seu nome"
			value={nome}
			erro={erros.nome ?? null}
			autocomplete="name"
			placeholder="Como quer ser chamado"
			maxlength={120}
			required
		/>
	{/if}

	<div class="flex flex-col gap-1.5">
		<Campo
			id="senha"
			name="senha"
			rotulo={contaExistente ? 'Sua senha atual' : 'Crie uma senha'}
			type="password"
			erro={erros.senha ?? null}
			autocomplete={contaExistente ? 'current-password' : 'new-password'}
			placeholder={contaExistente ? 'Sua senha' : `Mínimo de ${senhaMinima} caracteres`}
			aria-describedby={contaExistente ? undefined : 'dica-senha'}
			required
		/>
		{#if !contaExistente && !erros.senha}
			<p id="dica-senha" class="text-xs text-ink-3">Use pelo menos {senhaMinima} caracteres.</p>
		{/if}
	</div>

	{#if !contaExistente}
		<CaixaMarcacao id="termos" name="termos" erro={erros.termos ?? null} required>
			Li e aceito o termo de uso da plataforma.
		</CaixaMarcacao>
	{/if}

	<Botao type="submit" variante="primario" seta larguraTotal {carregando} class="mt-1">
		{carregando ? 'Entrando…' : contaExistente ? 'Entrar na escola' : 'Criar conta e entrar'}
	</Botao>
</form>
