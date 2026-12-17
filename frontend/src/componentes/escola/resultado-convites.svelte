<script lang="ts">
	import { Badge, Botao, CabecalhoCard, Card, MensagemErro } from '#componentes/ui/index.ts';
	import { formatarContagem } from '#lib/formatadores.ts';
	import type { ConvitesCriados, MotivoRecusa } from '#tipos/index.ts';

	/**
	 * Resultado por e-mail de um envio de convites, como o backend devolveu (UC-08).
	 * O e-mail quebra em várias linhas no mobile (sem truncar) e o aviso de "e-mail não saiu"
	 * vai numa linha de texto, não num badge, para não estourar a largura da tela.
	 */
	let { resultado, onfechar }: { resultado: ConvitesCriados; onfechar: () => void } = $props();

	const motivos: Record<MotivoRecusa, string> = {
		email_invalido: 'E-mail inválido',
		ja_e_membro: 'Já é membro da escola',
		convite_pendente: 'Já tem convite pendente'
	};

	const enviados = $derived(resultado.convidados.filter((c) => c.enviado).length);
	const naoSairam = $derived(resultado.convidados.length - enviados);
	const resumo = $derived(
		[
			formatarContagem(enviados, 'enviado', 'enviados'),
			naoSairam > 0 && `${naoSairam} sem e-mail`,
			resultado.recusados.length > 0 &&
				formatarContagem(resultado.recusados.length, 'recusado', 'recusados')
		]
			.filter(Boolean)
			.join(' · ')
	);
</script>

<Card class="max-sm:p-4">
	<div class="flex flex-col gap-3">
		<CabecalhoCard
			titulo="Resultado do envio"
			subtitulo={resumo}
			subtituloAoVivo
			class="flex-nowrap"
		>
			{#snippet acoes()}
				<Botao variante="ghost" class="h-11 shrink-0 px-4 sm:h-9" onclick={onfechar}>Fechar</Botao>
			{/snippet}
		</CabecalhoCard>
		<ul class="divide-y divide-line" aria-label="Resultado por e-mail">
			{#each resultado.convidados as c (c.id)}
				<li class="flex flex-col gap-1.5 py-3">
					<div class="flex items-start justify-between gap-3">
						<span class="min-w-0 text-sm wrap-anywhere text-ink">{c.email}</span>
						{#if c.enviado}
							<Badge variante="accent">Enviado</Badge>
						{:else}
							<Badge variante="danger">Não enviado</Badge>
						{/if}
					</div>
					{#if !c.enviado}
						<MensagemErro class="text-ink-2">
							O convite foi criado, mas o e-mail não saiu. Reenvie pela lista.
						</MensagemErro>
					{/if}
				</li>
			{/each}
			{#each resultado.recusados as r (r.email)}
				<li class="flex items-start justify-between gap-3 py-3">
					<span class="min-w-0 text-sm wrap-anywhere text-ink">{r.email}</span>
					<Badge variante="neutra">{motivos[r.motivo] ?? r.motivo}</Badge>
				</li>
			{/each}
		</ul>
	</div>
</Card>
