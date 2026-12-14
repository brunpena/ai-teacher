<script lang="ts">
	import { Badge, BotaoIcone, LinhaLista } from '#componentes/ui/index.ts';
	import { formatarTamanho } from '#lib/materiais.ts';
	import type { EnvioEmAndamento } from '#hooks/use-materiais.svelte.ts';

	/** Linha de um arquivo em envio: barra de progresso do upload ou o erro, com opção de dispensar. */
	let { envio, ondescartar }: { envio: EnvioEmAndamento; ondescartar: (chave: number) => void } =
		$props();

	const rotulo = $derived(
		{
			preparando: 'Preparando…',
			enviando: `Enviando ${envio.progresso}%`,
			registrando: 'Registrando…',
			erro: 'Falhou'
		}[envio.etapa]
	);
</script>

<LinhaLista
	titulo={envio.nome}
	descricao={envio.etapa === 'erro' ? envio.erro : formatarTamanho(envio.tamanho)}
	icone="upload"
>
	{#snippet fim()}
		<Badge variante={envio.etapa === 'erro' ? 'danger' : 'primary'}>{rotulo}</Badge>
		{#if envio.etapa === 'erro'}
			<BotaoIcone
				icone="fechar"
				rotulo="Dispensar {envio.nome}"
				onclick={() => ondescartar(envio.chave)}
			/>
		{/if}
	{/snippet}
</LinhaLista>
{#if envio.etapa !== 'erro'}
	<li class="pb-3 pl-12">
		<div
			role="progressbar"
			aria-label="Envio de {envio.nome}"
			aria-valuemin="0"
			aria-valuemax="100"
			aria-valuenow={envio.progresso}
			class="h-1.5 overflow-hidden rounded-full bg-muted"
		>
			<div
				class="h-full rounded-full bg-primary transition-[width] duration-200 ease-out motion-reduce:transition-none"
				style:width="{envio.progresso}%"
			></div>
		</div>
	</li>
{/if}
