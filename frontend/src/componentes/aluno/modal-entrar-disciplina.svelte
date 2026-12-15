<script lang="ts">
	import { enhance } from '$app/forms';
	import { Aviso, Botao, Campo, Modal } from '#componentes/ui/index.ts';

	/**
	 * Modal para o aluno já logado entrar em outra disciplina com código e senha (UC-24).
	 * Envia para a action `?/entrar` da página, que fala com a API no servidor. Os erros da
	 * API (código inválido, entradas fechadas, limite de tentativas) aparecem no topo; o foco
	 * volta para o código. Ao abrir de novo, o erro da tentativa anterior não aparece.
	 */
	let {
		aberto = $bindable(false),
		erro = null,
		codigo = '',
		onentrou
	}: {
		aberto?: boolean;
		erro?: string | null;
		codigo?: string;
		/** Chamado depois que a API aceitou a entrada e a lista foi recarregada. */
		onentrou?: (nomeDaDisciplina: string) => void;
	} = $props();

	let carregando = $state(false);
	/** Esconde o erro da tentativa anterior até o próximo envio. */
	let erroAntigo = $state(false);
	const erroVisivel = $derived(erroAntigo ? null : erro);

	$effect(() => {
		if (!aberto) erroAntigo = true;
	});
</script>

<Modal
	bind:aberto
	titulo="Entrar em uma disciplina"
	descricao="Digite o código e a senha que o professor passou."
>
	<form
		id="form-entrar-disciplina"
		method="POST"
		action="?/entrar"
		class="flex flex-col gap-4"
		use:enhance={({ formElement }) => {
			carregando = true;
			erroAntigo = false;
			return async ({ result, update }) => {
				await update({ reset: result.type === 'success' });
				carregando = false;
				if (result.type === 'success') {
					aberto = false;
					onentrou?.(String(result.data?.nome ?? ''));
				} else {
					formElement.querySelector<HTMLInputElement>('#entrar-codigo')?.focus();
				}
			};
		}}
	>
		{#if erroVisivel}
			<Aviso>{erroVisivel}</Aviso>
		{/if}
		<Campo
			id="entrar-codigo"
			name="codigo"
			rotulo="Código da disciplina"
			value={codigo}
			autocomplete="off"
			autocapitalize="characters"
			autocorrect="off"
			spellcheck={false}
			inputmode="text"
			enterkeyhint="next"
			autofocus
			placeholder="Ex.: ALG-2026"
			maxlength={40}
			required
		/>
		<Campo
			id="entrar-senha"
			name="senha"
			rotulo="Senha da disciplina"
			type="password"
			autocomplete="off"
			enterkeyhint="go"
			placeholder="Senha passada pelo professor"
			required
		/>
	</form>
	{#snippet rodape()}
		<Botao variante="ghost" onclick={() => (aberto = false)}>Cancelar</Botao>
		<Botao type="submit" form="form-entrar-disciplina" variante="primario" {carregando}>
			{carregando ? 'Entrando…' : 'Entrar na disciplina'}
		</Botao>
	{/snippet}
</Modal>
