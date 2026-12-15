<script lang="ts">
	import { enhance } from '$app/forms';
	import { Aviso, Botao, CaixaMarcacao, Campo } from '#componentes/ui/index.ts';

	/**
	 * Entrar na disciplina com código e senha (UC-24, RF-44). Quem já tem conta confirma
	 * com a senha da conta; quem não tem cria a conta no mesmo passo. O modo vem da URL
	 * (`?modo=nova`), então os dois links funcionam também sem JavaScript. Quem valida é
	 * a API; os `required` aqui são só ajuda.
	 */
	let {
		modo = 'conta',
		erro = null,
		erros = {},
		valores = {},
		senhaMinima = 8
	}: {
		modo?: 'conta' | 'nova';
		erro?: string | null;
		erros?: { codigo?: string; senhaDisciplina?: string; senha?: string; termos?: string };
		valores?: { codigo?: string; email?: string; nome?: string };
		senhaMinima?: number;
	} = $props();

	const uid = $props.id();
	let carregando = $state(false);
	const nova = $derived(modo === 'nova');
	const abas = $derived([
		{ rotulo: 'Já tenho conta', href: '?modo=conta', ativo: !nova },
		{ rotulo: 'Criar conta', href: '?modo=nova', ativo: nova }
	]);
</script>

<nav
	aria-label="Tipo de acesso"
	class="mb-6 grid grid-cols-2 gap-1 rounded-full bg-muted p-1 text-sm font-medium"
>
	{#each abas as aba (aba.href)}
		<a
			href={aba.href}
			aria-current={aba.ativo ? 'page' : undefined}
			data-sveltekit-replacestate
			data-sveltekit-noscroll
			class={[
				'flex min-h-11 items-center justify-center rounded-full px-3 text-center leading-tight transition-colors duration-150 ease-out',
				'focus-visible:ring-2 focus-visible:ring-primary focus-visible:outline-none',
				aba.ativo ? 'bg-strong text-strong-ink' : 'text-ink-2 hover:text-ink'
			]}
		>
			{aba.rotulo}
		</a>
	{/each}
</nav>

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

	<input type="hidden" name="modo" value={modo} />

	<div class="grid gap-5 sm:grid-cols-2">
		<Campo
			id="{uid}-codigo"
			name="codigo"
			rotulo="Código da disciplina"
			value={valores.codigo ?? ''}
			erro={erros.codigo ?? null}
			autocomplete="off"
			autocapitalize="characters"
			spellcheck={false}
			placeholder="Ex.: ALG-2026"
			maxlength={40}
			required
		/>
		<Campo
			id="{uid}-senha-disciplina"
			name="senha_disciplina"
			rotulo="Senha da disciplina"
			type="password"
			erro={erros.senhaDisciplina ?? null}
			autocomplete="off"
			placeholder="Passada pelo professor"
			required
		/>
	</div>

	<hr class="border-line" />

	{#if nova}
		<Campo
			id="{uid}-nome"
			name="nome"
			rotulo="Seu nome"
			value={valores.nome ?? ''}
			autocomplete="name"
			autocapitalize="words"
			placeholder="Como quer ser chamado"
			minlength={2}
			maxlength={120}
			required
		/>
	{/if}
	<Campo
		id="{uid}-email"
		name="email"
		rotulo="E-mail"
		type="email"
		value={valores.email ?? ''}
		autocomplete={nova ? 'email' : 'username'}
		inputmode="email"
		autocapitalize="none"
		spellcheck={false}
		placeholder="voce@escola.edu.br"
		required
	/>
	<Campo
		id="{uid}-senha"
		name="senha"
		rotulo={nova ? 'Crie uma senha' : 'Senha da sua conta'}
		type="password"
		erro={erros.senha ?? null}
		autocomplete={nova ? 'new-password' : 'current-password'}
		placeholder={nova ? `Mínimo de ${senhaMinima} caracteres` : 'Sua senha'}
		dica={nova ? `Use pelo menos ${senhaMinima} caracteres.` : null}
		required
	/>

	{#if nova || erros.termos}
		<CaixaMarcacao id="{uid}-termos" name="termos" erro={erros.termos ?? null} required>
			Li e aceito o termo de uso da plataforma.
		</CaixaMarcacao>
	{/if}

	<Botao type="submit" variante="primario" seta larguraTotal {carregando} class="mt-1">
		{carregando ? 'Entrando…' : nova ? 'Criar conta e entrar' : 'Entrar na disciplina'}
	</Botao>
</form>
