<script lang="ts">
	import { AreaTexto, Botao, Campo, Modal } from '#componentes/ui/index.ts';

	/**
	 * Colar texto em vez de enviar arquivo (UC-13): o texto vira um arquivo `.txt` e segue o
	 * mesmo envio dos PDFs. O título vira o nome do arquivo, que aparece nas fontes do tutor.
	 */
	let {
		aberto = $bindable(false),
		onconfirmar
	}: {
		aberto?: boolean;
		onconfirmar: (arquivo: File) => void;
	} = $props();

	const uid = $props.id();
	let titulo = $state('');
	let texto = $state('');
	let erroTitulo = $state<string | null>(null);
	let erroTexto = $state<string | null>(null);

	/** Nome de arquivo seguro, sem caracteres que o storage ou o sistema recusam. */
	function nomeDoArquivo(valor: string): string {
		const limpo = valor
			.trim()
			.replace(/[\\/:*?"<>|]+/g, ' ')
			.replace(/\s+/g, ' ')
			.slice(0, 120)
			.trim();
		return `${limpo}.txt`;
	}

	function limpar() {
		titulo = '';
		texto = '';
		erroTitulo = null;
		erroTexto = null;
	}

	function confirmar(evento: SubmitEvent) {
		evento.preventDefault();
		erroTitulo = titulo.trim() ? null : 'Dê um título ao texto.';
		erroTexto = texto.trim() ? null : 'Cole ou escreva o texto do material.';
		if (erroTitulo || erroTexto) return;
		const arquivo = new File([texto], nomeDoArquivo(titulo), { type: 'text/plain' });
		onconfirmar(arquivo);
		limpar();
		aberto = false;
	}
</script>

<Modal
	bind:aberto
	titulo="Colar texto"
	descricao="O texto entra como material da disciplina, igual a um arquivo enviado."
	onfechar={limpar}
	class="sm:max-w-2xl"
>
	<form id="{uid}-form" class="flex flex-col gap-4" onsubmit={confirmar} novalidate>
		<Campo
			id="{uid}-titulo"
			rotulo="Título"
			placeholder="Ex.: Aula 3 — Laços de repetição"
			bind:value={titulo}
			erro={erroTitulo}
			maxlength={120}
		/>
		<AreaTexto
			id="{uid}-texto"
			rotulo="Texto"
			placeholder="Cole aqui o conteúdo da aula. Markdown e blocos de código são aceitos."
			bind:value={texto}
			erro={erroTexto}
			class="[&_textarea]:min-h-40 md:[&_textarea]:min-h-64"
		/>
	</form>
	{#snippet rodape()}
		<Botao variante="ghost" onclick={() => (aberto = false)}>Cancelar</Botao>
		<Botao type="submit" form="{uid}-form">Enviar texto</Botao>
	{/snippet}
</Modal>
