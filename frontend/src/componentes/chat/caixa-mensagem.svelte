<script lang="ts">
	import { MediaQuery } from 'svelte/reactivity';
	import Icone from '#componentes/ui/icone.svelte';

	/**
	 * Caixa de mensagem (DESIGN.md, seção 7): pílula `muted` com botão circular `primary`.
	 * Enter envia e Shift+Enter quebra a linha. Enquanto o tutor responde, o botão vira "Parar".
	 * O tamanho máximo da pergunta é conferido pelo backend (MAX_CARACTERES_MENSAGEM).
	 * No mobile (MOBILE.md, seção 4.3): pílula `card` com sombra, texto de 16px (sem o zoom do
	 * iOS), placeholder curto e, embaixo, o lembrete de que o tutor usa só o material (RN-04).
	 */
	let {
		valor = $bindable(''),
		gerando = false,
		desabilitado = false,
		motivoDesabilitado = null,
		placeholder,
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
	const mobile = new MediaQuery('max-width: 767.98px');
	const textoVazio = $derived(
		placeholder ??
			(mobile.current ? 'Pergunte ao tutor…' : 'Pergunte algo sobre o material da disciplina…')
	);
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
			'flex items-end gap-2 rounded-[28px] border border-line py-1.5 pr-1.5 pl-5',
			'bg-card shadow-card md:bg-muted md:shadow-none',
			'focus-within:ring-2 focus-within:ring-primary focus-within:ring-offset-2 focus-within:ring-offset-canvas md:focus-within:ring-offset-card',
			desabilitado && 'opacity-70'
		]}
	>
		<label for="{uid}-mensagem" class="sr-only">Sua pergunta</label>
		<textarea
			bind:this={campo}
			bind:value={valor}
			id="{uid}-mensagem"
			rows="1"
			placeholder={textoVazio}
			enterkeyhint="send"
			disabled={desabilitado}
			aria-describedby={motivoDesabilitado ? `${uid}-motivo` : `${uid}-dica`}
			onkeydown={aoTeclar}
			class="max-h-48 min-h-10 flex-1 resize-none bg-transparent py-2.5 text-base text-ink md:text-sm placeholder:text-ink-3 focus:outline-none disabled:cursor-not-allowed"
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
				class="grid size-10 shrink-0 place-items-center rounded-full bg-primary text-primary-ink transition-colors duration-150 ease-out hover:bg-primary-hover focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-50"
			>
				<Icone nome="enviar" tamanho={18} />
			</button>
		{/if}
	</div>
	{#if motivoDesabilitado}
		<p id="{uid}-motivo" class="px-5 text-xs text-ink-2">{motivoDesabilitado}</p>
	{:else}
		<p id="{uid}-dica" class="px-5 text-xs text-ink-3 max-md:text-center max-md:text-[11px]">
			<span class="max-md:hidden">Enter envia · Shift + Enter quebra a linha</span>
			<span class="md:hidden">O tutor responde só com o material da disciplina.</span>
		</p>
	{/if}
</form>
