<script lang="ts">
	import { Aviso, Botao, Modal } from '#componentes/ui/index.ts';
	import type { DisciplinaCriada } from '#tipos/index.ts';

	/**
	 * Código e senha de acesso da disciplina recém-criada (RN-16). A senha só existe nesta
	 * resposta: guardada como hash, não aparece de novo.
	 */
	let {
		disciplina = null,
		onfechar
	}: { disciplina?: DisciplinaCriada | null; onfechar: () => void } = $props();
</script>

<Modal
	aberto={disciplina !== null}
	{onfechar}
	titulo="Disciplina criada"
	descricao="Passe estes dados aos alunos para que entrem na disciplina."
>
	{#if disciplina}
		<div class="flex flex-col gap-4">
			<p class="text-sm font-medium text-ink">{disciplina.nome}</p>
			<dl class="grid gap-3 sm:grid-cols-2">
				<div class="rounded-tile bg-muted p-4">
					<dt class="text-xs text-ink-2">Código de acesso</dt>
					<dd class="mt-1 font-mono text-lg font-semibold break-all text-ink">
						{disciplina.codigo_acesso ?? '—'}
					</dd>
				</div>
				<div class="rounded-tile bg-muted p-4">
					<dt class="text-xs text-ink-2">Senha de acesso</dt>
					<dd class="mt-1 font-mono text-lg font-semibold break-all text-ink">
						{disciplina.senha_acesso}
					</dd>
				</div>
			</dl>
			<Aviso tipo="info">
				Anote a senha agora: ela não aparecerá de novo. Se perdê-la, será preciso gerar outra.
			</Aviso>
		</div>
	{/if}
	{#snippet rodape()}
		<Botao onclick={onfechar}>Entendi, anotei</Botao>
	{/snippet}
</Modal>
