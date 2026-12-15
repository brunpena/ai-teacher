<script lang="ts">
	import { AreaTexto, Botao, Campo } from '#componentes/ui/index.ts';
	import type { DisciplinaCriar } from '#tipos/index.ts';

	/**
	 * Campos de uma disciplina (UC-09, RF-13): nome, código, período e descrição.
	 * Na edição, campo vazio vira `null` e apaga o valor.
	 */
	let {
		inicial = null,
		rotuloEnviar,
		salvando = false,
		desabilitado = false,
		idBase = 'disciplina',
		onenviar
	}: {
		inicial?: {
			nome: string;
			codigo: string | null;
			periodo: string | null;
			descricao: string | null;
		} | null;
		rotuloEnviar: string;
		salvando?: boolean;
		desabilitado?: boolean;
		idBase?: string;
		onenviar: (dados: DisciplinaCriar) => Promise<boolean>;
	} = $props();

	// svelte-ignore state_referenced_locally (valor inicial do formulário; a página remonta com {#key})
	let nome = $state(inicial?.nome ?? '');
	// svelte-ignore state_referenced_locally (valor inicial do formulário; a página remonta com {#key})
	let codigo = $state(inicial?.codigo ?? '');
	// svelte-ignore state_referenced_locally (valor inicial do formulário; a página remonta com {#key})
	let periodo = $state(inicial?.periodo ?? '');
	// svelte-ignore state_referenced_locally (valor inicial do formulário; a página remonta com {#key})
	let descricao = $state(inicial?.descricao ?? '');
	let erroNome = $state<string | null>(null);

	async function enviar(evento: SubmitEvent) {
		evento.preventDefault();
		if (!nome.trim()) {
			erroNome = 'Informe o nome da disciplina.';
			return;
		}
		erroNome = null;
		const ok = await onenviar({
			nome: nome.trim(),
			codigo: codigo.trim() || null,
			periodo: periodo.trim() || null,
			descricao: descricao.trim() || null
		});
		if (ok && !inicial) {
			nome = codigo = periodo = descricao = '';
		}
	}
</script>

<form onsubmit={enviar} class="flex flex-col gap-4" novalidate>
	<Campo
		id="{idBase}-nome"
		rotulo="Nome"
		bind:value={nome}
		erro={erroNome}
		disabled={desabilitado}
		autocomplete="off"
		oninput={() => (erroNome = null)}
	/>
	<div class="grid gap-4 sm:grid-cols-2">
		<Campo
			id="{idBase}-codigo"
			rotulo="Código (opcional)"
			bind:value={codigo}
			placeholder="LP-2027-1"
			autocapitalize="characters"
			autocomplete="off"
			spellcheck={false}
			disabled={desabilitado}
		/>
		<Campo
			id="{idBase}-periodo"
			rotulo="Período (opcional)"
			bind:value={periodo}
			placeholder="2027/1"
			autocomplete="off"
			disabled={desabilitado}
		/>
	</div>
	<AreaTexto
		id="{idBase}-descricao"
		rotulo="Descrição (opcional)"
		bind:value={descricao}
		disabled={desabilitado}
	/>
	<div class="flex justify-end">
		<Botao type="submit" class="max-sm:w-full" carregando={salvando} disabled={desabilitado}>
			{rotuloEnviar}
		</Botao>
	</div>
</form>
