<script lang="ts">
	import { AreaTexto, Botao, Card, Selecao } from '#componentes/ui/index.ts';
	import type { ConvidarMembros, PapelConvidado } from '#tipos/index.ts';

	/**
	 * Convite por e-mail (UC-08, RF-11): um endereço ou uma lista colada, separada por
	 * linha, vírgula ou ponto e vírgula. O papel vale para todos os e-mails do envio.
	 */
	let {
		enviando = false,
		sufixoId = '',
		onenviar
	}: {
		enviando?: boolean;
		sufixoId?: string;
		onenviar: (dados: ConvidarMembros) => Promise<boolean>;
	} = $props();

	let texto = $state('');
	let papel = $state<PapelConvidado>('aluno');
	let erro = $state<string | null>(null);

	function extrair(bruto: string): string[] {
		const vistos = new Set<string>();
		for (const parte of bruto.split(/[\s,;]+/)) {
			const email = parte.trim().toLowerCase();
			if (email) vistos.add(email);
		}
		return [...vistos];
	}

	const quantidade = $derived(extrair(texto).length);

	async function enviar(evento: SubmitEvent) {
		evento.preventDefault();
		const emails = extrair(texto);
		if (emails.length === 0) {
			erro = 'Informe ao menos um e-mail.';
			return;
		}
		erro = null;
		if (await onenviar({ emails, papel })) texto = '';
	}
</script>

<Card class="max-sm:p-4">
	<form onsubmit={enviar} class="flex flex-col gap-4" novalidate>
		<h2 class="text-[15px] font-semibold text-ink">Novo convite</h2>
		<AreaTexto
			id="convite-emails{sufixoId}"
			rotulo="E-mails"
			bind:value={texto}
			{erro}
			dica="Um por linha, ou separados por vírgula. Cole a lista inteira de uma vez, se quiser."
			placeholder="ana@escola.com.br&#10;bruno@escola.com.br"
			inputmode="email"
			autocapitalize="off"
			autocomplete="off"
			spellcheck={false}
			rows={4}
			disabled={enviando}
			oninput={() => (erro = null)}
		/>
		<Selecao id="convite-papel{sufixoId}" rotulo="Papel" bind:value={papel} disabled={enviando}>
			<option value="aluno">Aluno</option>
			<option value="professor">Professor</option>
		</Selecao>
		<div class="flex flex-col-reverse gap-3 sm:flex-row sm:items-center sm:justify-between">
			<p class="text-xs text-ink-2 tabular-nums max-sm:text-center" aria-live="polite">
				{quantidade}
				{quantidade === 1 ? 'e-mail' : 'e-mails'}
			</p>
			<Botao type="submit" class="max-sm:w-full" carregando={enviando} seta>
				Enviar convites
			</Botao>
		</div>
	</form>
</Card>
