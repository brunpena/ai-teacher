<script lang="ts">
	import Icone from '#componentes/ui/icone.svelte';

	/**
	 * Caixa de mensagem (DESIGN.md, seção 7): pílula `muted` com botão circular `primary`.
	 * Enter envia e Shift+Enter quebra a linha. Enquanto o tutor responde, o botão vira "Parar".
	 * O tamanho máximo da pergunta é conferido pelo backend (MAX_CARACTERES_MENSAGEM).
	 */
	let {
		valor = $bindable(''),
		gerando = false,
		desabilitado = false,
		motivoDesabilitado = null,
		placeholder = 'Pergunte algo sobre o material da disciplina…',
		onenviar,
		oncancelar
	}: {
		valor?: string;
		gerando?: boolean;
		desabilitado?: boolean;
		motivoDesabilitado?: string | null;
		placeholder?: string;
		onenviar: (texto: string) => void;
		oncancelar?: () => void;
	} = $props();

	const uid = $props.id();
	let campo = $state<HTMLTextAreaElement>();
	const podeEnviar = $derived(!desabilitado && !gerando && valor.trim().length > 0);

	// Cresce com o texto até um teto e depois rola
	$effect(() => {
		void valor;
		if (!campo) return;
		campo.style.height = 'auto';
		campo.style.height = `${Math.min(campo.scrollHeight, 192)}px`;
	});

	function enviar() {
		if (podeEnviar) onenviar(valor);
	}

	function aoTeclar(evento: KeyboardEvent) {
		if (evento.key === 'Enter' && !evento.shiftKey && !evento.isComposing) {
			evento.preventDefault();
			enviar();
		}
	}

	/** Devolve o foco para a caixa (ex.: depois de enviar). */
	export function focar() {
		campo?.focus();
	}
</script>

<form
	class="flex flex-col gap-1.5"
	onsubmit={(e) => {
		e.preventDefault();
		enviar();
	}}
>
	<div
		class={[
			'flex items-end gap-2 rounded-[28px] border border-line bg-muted py-1.5 pr-1.5 pl-5',
			'focus-within:ring-2 focus-within:ring-primary focus-within:ring-offset-2 focus-within:ring-offset-card',
			desabilitado && 'opacity-70'
		]}
	>
		<label for="{uid}-mensagem" class="sr-only">Sua pergunta</label>
		<textarea
			bind:this={campo}
			bind:value={valor}
			id="{uid}-mensagem"
			rows="1"
			{placeholder}
			disabled={desabilitado}
			aria-describedby={motivoDesabilitado ? `${uid}-motivo` : `${uid}-dica`}
			onkeydown={aoTeclar}
			class="max-h-48 min-h-10 flex-1 resize-none bg-transparent py-2.5 text-sm text-ink placeholder:text-ink-3 focus:outline-none disabled:cursor-not-allowed"
		></textarea>
		{#if gerando && oncancelar}
			<button
				type="button"
				onclick={oncancelar}
				aria-label="Parar resposta"
				title="Parar resposta"
				class="grid size-10 shrink-0 place-items-center rounded-full bg-strong text-strong-ink transition-colors duration-150 ease-out focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none"
			>
				<Icone nome="parar" tamanho={16} />
			</button>
		{:else}
			<button
				type="submit"
				disabled={!podeEnviar}
				aria-label="Enviar pergunta"
				title="Enviar pergunta"
				class="grid size-10 shrink-0 place-items-center rounded-full bg-primary text-white transition-colors duration-150 ease-out hover:bg-primary-hover focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-50"
			>
				<Icone nome="enviar" tamanho={18} />
			</button>
		{/if}
	</div>
	{#if motivoDesabilitado}
		<p id="{uid}-motivo" class="px-5 text-xs text-ink-2">{motivoDesabilitado}</p>
	{:else}
		<p id="{uid}-dica" class="px-5 text-xs text-ink-3 max-sm:sr-only">
			Enter envia · Shift + Enter quebra a linha
		</p>
	{/if}
</form>
