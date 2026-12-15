<script lang="ts">
	import { Aviso, Botao, Icone, Modal } from '#componentes/ui/index.ts';
	import { copiarTexto } from '#hooks/use-acesso-disciplina.svelte.ts';
	import type { DisciplinaCriada } from '#tipos/index.ts';

	/**
	 * Código e senha de acesso da disciplina recém-criada (RN-16). A senha só existe nesta
	 * resposta: guardada como hash, não aparece de novo. Cada valor tem um botão de copiar
	 * (alvo de 44px), para funcionar bem no celular.
	 */
	let {
		disciplina = null,
		onfechar
	}: { disciplina?: DisciplinaCriada | null; onfechar: () => void } = $props();

	const credenciais = $derived(
		disciplina
			? [
					{ rotulo: 'Código de acesso', nome: 'Código', valor: disciplina.codigo_acesso },
					{ rotulo: 'Senha de acesso', nome: 'Senha', valor: disciplina.senha_acesso }
				]
			: []
	);
</script>

<Modal
	aberto={disciplina !== null}
	{onfechar}
	titulo="Disciplina criada"
	descricao="Passe estes dados aos alunos para que entrem na disciplina."
>
	{#if disciplina}
		<div class="flex flex-col gap-4">
			<p class="text-sm font-medium wrap-anywhere text-ink">{disciplina.nome}</p>
			<dl class="flex flex-col gap-3">
				{#each credenciais as c (c.rotulo)}
					<div class="flex items-center gap-3 rounded-tile bg-muted p-3 pl-4">
						<div class="min-w-0 flex-1">
							<dt class="text-xs text-ink-2">{c.rotulo}</dt>
							<dd
								class="mt-0.5 font-display text-lg font-bold tracking-wide break-all text-ink tabular-nums select-all"
							>
								{c.valor ?? '—'}
							</dd>
						</div>
						{#if c.valor}
							<Botao
								variante="secundario"
								class="h-11 shrink-0 px-4"
								aria-label="Copiar {c.rotulo.toLowerCase()}"
								onclick={() => copiarTexto(c.valor ?? '', c.nome)}
							>
								<Icone nome="documento" tamanho={18} />
								<span class="max-[359px]:sr-only">Copiar</span>
							</Botao>
						{/if}
					</div>
				{/each}
			</dl>
			<Aviso tipo="info">
				Anote a senha agora: ela não aparecerá de novo. Se perdê-la, será preciso gerar outra.
			</Aviso>
		</div>
	{/if}
	{#snippet rodape()}
		<Botao class="max-sm:w-full" onclick={onfechar}>Entendi, anotei</Botao>
	{/snippet}
</Modal>
