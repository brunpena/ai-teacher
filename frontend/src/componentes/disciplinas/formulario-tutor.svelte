<script lang="ts">
	import { Aviso, Botao, CaixaMarcacao, Campo, Card } from '#componentes/ui/index.ts';
	import { useTutorDisciplina } from '#hooks/use-tutor-disciplina.svelte.ts';
	import type { NivelAjuda, Tutor } from '#tipos/index.ts';

	/** Configuração do tutor da disciplina (UC-12, RF-19, RF-20). */
	let { disciplinaId, tutorInicial }: { disciplinaId: string; tutorInicial: Tutor } = $props();

	// O formulário parte dos valores iniciais; o hook guarda o estado depois disso.
	// svelte-ignore state_referenced_locally
	const f = useTutorDisciplina(() => disciplinaId, tutorInicial);

	const niveis: { valor: NivelAjuda; titulo: string; descricao: string }[] = [
		{ valor: 'dica', titulo: 'Dica', descricao: 'Só aponta o caminho; o aluno resolve sozinho.' },
		{ valor: 'guiado', titulo: 'Guiado', descricao: 'Resolve junto com o aluno, passo a passo.' },
		{
			valor: 'completo',
			titulo: 'Completo',
			descricao: 'Pode mostrar a resolução inteira, com explicação.'
		}
	];

	function enviar(evento: SubmitEvent) {
		evento.preventDefault();
		f.salvar();
	}
</script>

<form onsubmit={enviar} class="flex flex-col gap-5" novalidate>
	{#if !f.tutor.liberado}
		<Aviso tipo="info">
			{f.tutor.aviso ?? 'O tutor ainda não está liberado para os alunos.'}
		</Aviso>
	{/if}

	<Card class="flex flex-col gap-5">
		<Campo
			id="tutor-nome"
			rotulo="Nome do tutor"
			placeholder="Ex.: Prof. Ana (IA)"
			maxlength={80}
			autocomplete="off"
			bind:value={f.nome}
			erro={f.erroNome}
		/>

		<div class="flex flex-col gap-1.5">
			<label for="tutor-instrucoes" class="text-sm font-medium text-ink">
				Instruções de estilo
			</label>
			<textarea
				id="tutor-instrucoes"
				rows="6"
				bind:value={f.instrucoes}
				placeholder="Como o tutor deve explicar: linguagem, exemplos preferidos, o que cobrar do aluno."
				aria-invalid={f.erroInstrucoes ? true : undefined}
				aria-describedby={f.erroInstrucoes ? 'tutor-instrucoes-erro' : undefined}
				class={[
					'w-full resize-y rounded-tile border bg-muted px-4 py-3 text-[15px] text-ink placeholder:text-ink-3',
					'transition-colors duration-150 ease-out',
					'focus-visible:border-primary focus-visible:bg-card focus-visible:ring-2 focus-visible:ring-primary/25 focus-visible:outline-none',
					f.erroInstrucoes ? 'border-danger' : 'border-transparent'
				]}></textarea>
			{#if f.erroInstrucoes}
				<p id="tutor-instrucoes-erro" class="text-xs text-ink">{f.erroInstrucoes}</p>
			{/if}
		</div>

		<fieldset class="flex flex-col gap-3">
			<legend class="mb-1 text-sm font-medium text-ink">Nível de ajuda</legend>
			<div class="grid gap-3 sm:grid-cols-3">
				{#each niveis as n (n.valor)}
					<label
						class={[
							'flex cursor-pointer flex-col gap-1 rounded-tile border p-4 transition-colors duration-150 ease-out',
							'has-[:focus-visible]:ring-2 has-[:focus-visible]:ring-primary has-[:focus-visible]:ring-offset-2 has-[:focus-visible]:ring-offset-card',
							f.nivelAjuda === n.valor
								? 'border-primary bg-primary-soft'
								: 'border-line bg-card hover:bg-muted'
						]}
					>
						<span class="flex items-center gap-2">
							<input
								type="radio"
								name="nivel-ajuda"
								value={n.valor}
								bind:group={f.nivelAjuda}
								class="size-4 accent-primary focus:outline-none"
							/>
							<span
								class={[
									'text-sm font-semibold',
									f.nivelAjuda === n.valor ? 'text-primary-soft-ink' : 'text-ink'
								]}
							>
								{n.titulo}
							</span>
						</span>
						<span
							class={['text-xs', f.nivelAjuda === n.valor ? 'text-primary-soft-ink' : 'text-ink-2']}
						>
							{n.descricao}
						</span>
					</label>
				{/each}
			</div>
		</fieldset>

		<CaixaMarcacao id="tutor-nao-resolver" bind:checked={f.naoResolverProvas}>
			Não resolver questões de listas e provas
		</CaixaMarcacao>
	</Card>

	{#if f.erroGeral}
		<Aviso>{f.erroGeral}</Aviso>
	{/if}

	<div class="flex justify-end">
		<Botao type="submit" carregando={f.salvando} disabled={!f.alterado}>Salvar tutor</Botao>
	</div>
</form>
