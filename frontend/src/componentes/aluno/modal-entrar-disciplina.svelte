<script lang="ts">
	import { enhance } from '$app/forms';
	import { Aviso, Botao, Campo, Modal } from '#componentes/ui/index.ts';

	/**
	 * Modal para o aluno já logado entrar em outra disciplina com código e senha (UC-24).
	 * Envia para a action `?/entrar` da página, que fala com a API no servidor. Os erros da
	 * API (código inválido, entradas fechadas, limite de tentativas) aparecem no topo.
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
		use:enhance={() => {
			carregando = true;
			return async ({ result, update }) => {
				await update({ reset: result.type === 'success' });
				carregando = false;
				if (result.type === 'success') {
					aberto = false;
					onentrou?.(String(result.data?.nome ?? ''));
				}
			};
		}}
	>
		{#if erro}
			<Aviso>{erro}</Aviso>
		{/if}
		<Campo
			id="entrar-codigo"
			name="codigo"
			rotulo="Código da disciplina"
			value={codigo}
			autocomplete="off"
			autocapitalize="characters"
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
