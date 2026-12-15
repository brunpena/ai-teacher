<script lang="ts">
	import { Aviso, Badge, Botao, Card, Icone } from '#componentes/ui/index.ts';
	import { copiarTexto, useAcessoDisciplina } from '#hooks/use-acesso-disciplina.svelte.ts';
	import type { Acesso } from '#tipos/index.ts';
	import ModalEditarAcesso from './modal-editar-acesso.svelte';

	/**
	 * Código e senha de acesso da disciplina (UC-10, RF-15, RN-16).
	 * O código fica sempre visível e pode ser trocado. A senha pode ser gerada pelo sistema ou
	 * escolhida pelo professor, e só aparece logo depois disso.
	 */
	let { disciplinaId, acessoInicial }: { disciplinaId: string; acessoInicial: Acesso } = $props();

	// svelte-ignore state_referenced_locally
	const a = useAcessoDisciplina(() => disciplinaId, acessoInicial);

	let editandoCodigo = $state(false);
	let definindoSenha = $state(false);
</script>

<Card class="flex flex-col gap-5 max-sm:p-4">
	<header class="flex flex-wrap items-start justify-between gap-3">
		<div class="min-w-0">
			<h2 class="text-[15px] font-semibold text-ink">Código e senha de acesso</h2>
			<p class="mt-0.5 text-xs text-ink-2">
				O aluno entra na disciplina informando o código e a senha.
			</p>
		</div>
		<Badge variante={a.acesso.entradas_abertas ? 'accent' : 'neutra'}>
			{a.acesso.entradas_abertas ? 'Entradas abertas' : 'Entradas fechadas'}
		</Badge>
	</header>

	<div class="flex flex-col gap-1.5">
		<span class="text-sm font-medium text-ink">Código de acesso</span>
		<div class="flex items-center gap-2">
			<code
				class="flex h-12 min-w-0 flex-1 items-center rounded-tile bg-muted px-4 font-display text-lg font-bold tracking-wide text-ink tabular-nums"
			>
				<span class="truncate">{a.acesso.codigo_acesso}</span>
			</code>
			<Botao
				variante="secundario"
				class="shrink-0 max-sm:px-4"
				aria-label="Copiar código de acesso"
				onclick={() => copiarTexto(a.acesso.codigo_acesso, 'Código')}
			>
				<Icone nome="documento" tamanho={18} /> Copiar
			</Botao>
		</div>
		<div>
			<Botao variante="ghost" onclick={() => (editandoCodigo = true)}>Alterar código</Botao>
		</div>
	</div>

	<div class="flex flex-col gap-3">
		<span class="text-sm font-medium text-ink">Senha</span>
		{#if a.senhaNova}
			<Aviso tipo="info">
				Anote esta senha agora. Ela aparece só desta vez e não pode ser vista depois. Se perder,
				gere outra.
			</Aviso>
			<div class="flex items-center gap-2">
				<code
					class="flex h-12 min-w-0 flex-1 items-center rounded-tile bg-lavender-soft px-4 font-display text-lg font-bold tracking-wide text-ink tabular-nums"
				>
					<span class="truncate select-all">{a.senhaNova}</span>
				</code>
				<Botao
					variante="secundario"
					class="shrink-0 max-sm:px-4"
					aria-label="Copiar senha"
					onclick={() => copiarTexto(a.senhaNova ?? '', 'Senha')}
				>
					<Icone nome="documento" tamanho={18} /> Copiar
				</Botao>
			</div>
			<div>
				<Botao variante="ghost" onclick={a.esconderSenha}>Já anotei, ocultar</Botao>
			</div>
		{:else}
			<p class="text-sm text-ink-2">
				{a.acesso.senha_definida
					? 'A senha está definida e guardada com segurança, por isso não pode ser exibida.'
					: 'Ainda não há senha definida. Gere uma para os alunos poderem entrar.'}
			</p>
		{/if}
		<p class="text-xs text-ink-2">
			Trocar a senha não remove quem já entrou; só vale para os próximos.
		</p>
		<div class="flex flex-wrap gap-2">
			<Botao variante="secundario" carregando={a.gerando} onclick={a.gerarSenha}>
				{a.acesso.senha_definida ? 'Gerar nova senha' : 'Gerar senha'}
			</Botao>
			<Botao variante="ghost" onclick={() => (definindoSenha = true)}>Definir minha senha</Botao>
		</div>
	</div>

	<div class="flex flex-wrap items-center justify-between gap-3 border-t border-line pt-4">
		<div>
			<p class="text-sm font-medium text-ink">Novas entradas</p>
			<p class="text-xs text-ink-2">
				{a.acesso.entradas_abertas
					? 'Alunos com código e senha podem entrar agora.'
					: 'Ninguém novo consegue entrar enquanto estiver fechado.'}
			</p>
		</div>
		<Botao
			variante="ghost"
			carregando={a.alternando}
			onclick={() => a.definirEntradas(!a.acesso.entradas_abertas)}
		>
			{a.acesso.entradas_abertas ? 'Fechar entradas' : 'Abrir entradas'}
		</Botao>
	</div>

	{#if a.erro}
		<Aviso>{a.erro}</Aviso>
	{/if}
</Card>

<ModalEditarAcesso
	bind:aberto={editandoCodigo}
	id="acesso-codigo-{disciplinaId}"
	titulo="Alterar código de acesso"
	descricao="Os alunos vão precisar do código novo para entrar."
	rotulo="Código de acesso"
	dica="De 3 a 20 caracteres: letras sem acento, números e hífen."
	valorInicial={a.acesso.codigo_acesso}
	placeholder="Ex.: LP-2027-1"
	minimo={3}
	maximo={20}
	maiusculas
	rotuloSalvar="Salvar código"
	onsalvar={a.alterarCodigo}
/>

<ModalEditarAcesso
	bind:aberto={definindoSenha}
	id="acesso-senha-{disciplinaId}"
	titulo="Definir senha da disciplina"
	descricao="Escolha uma senha fácil de passar para a turma."
	rotulo="Nova senha"
	dica="Pelo menos {a.acesso.senha_minimo} caracteres. Ela fica visível aqui para você conferir."
	minimo={a.acesso.senha_minimo}
	maximo={100}
	rotuloSalvar="Salvar senha"
	onsalvar={a.definirSenha}
/>
