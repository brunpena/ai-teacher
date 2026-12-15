<script lang="ts">
	import { Aviso, Botao, Campo, Modal } from '#componentes/ui/index.ts';

	/**
	 * Modal para o professor ou o admin escolher o código ou a senha de acesso da
	 * disciplina (UC-10, RF-15). A validação final é do backend (formato e unicidade do
	 * código, mínimo da senha); o erro dele aparece no topo e o foco volta ao campo.
	 * `onsalvar` devolve a mensagem de erro, ou null quando deu certo (o modal fecha).
	 */
	let {
		aberto = $bindable(false),
		id,
		titulo,
		descricao,
		rotulo,
		dica,
		valorInicial = '',
		placeholder = '',
		minimo = 1,
		maximo,
		maiusculas = false,
		rotuloSalvar,
		onsalvar
	}: {
		aberto?: boolean;
		id: string;
		titulo: string;
		descricao: string;
		rotulo: string;
		dica: string;
		valorInicial?: string;
		placeholder?: string;
		minimo?: number;
		maximo: number;
		/** Mostra o texto em maiúsculas enquanto digita (o código é guardado assim). */
		maiusculas?: boolean;
		rotuloSalvar: string;
		onsalvar: (valor: string) => Promise<string | null>;
	} = $props();

	let valor = $state('');
	let erro = $state<string | null>(null);
	let salvando = $state(false);

	// Cada abertura começa do valor atual, sem o erro da tentativa anterior.
	$effect(() => {
		if (aberto) {
			valor = valorInicial;
			erro = null;
		}
	});

	async function salvar(evento: SubmitEvent) {
		evento.preventDefault();
		const limpo = valor.trim();
		if (limpo.length < minimo) {
			erro = `Use pelo menos ${minimo} caracteres.`;
			document.getElementById(id)?.focus();
			return;
		}
		salvando = true;
		erro = await onsalvar(limpo);
		salvando = false;
		if (erro) document.getElementById(id)?.focus();
		else aberto = false;
	}
</script>

<Modal bind:aberto {titulo} {descricao}>
	<form id="form-{id}" class="flex flex-col gap-4" onsubmit={salvar} novalidate>
		<Campo
			{id}
			{rotulo}
			{dica}
			{erro}
			{placeholder}
			bind:value={valor}
			class={maiusculas ? '[&_input]:uppercase' : ''}
			autocomplete="off"
			autocapitalize={maiusculas ? 'characters' : 'off'}
			autocorrect="off"
			spellcheck={false}
			enterkeyhint="done"
			maxlength={maximo}
			autofocus
			required
		/>
		<Aviso tipo="info">
			Quem já entrou na disciplina continua. A mudança vale para as próximas entradas.
		</Aviso>
	</form>
	{#snippet rodape()}
		<Botao variante="ghost" onclick={() => (aberto = false)}>Cancelar</Botao>
		<Botao type="submit" form="form-{id}" carregando={salvando}>{rotuloSalvar}</Botao>
	{/snippet}
</Modal>
