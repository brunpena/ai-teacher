<script lang="ts">
	import { Badge, Botao, Card, Icone } from '#componentes/ui/index.ts';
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
			`${enviados} ${enviados === 1 ? 'enviado' : 'enviados'}`,
			naoSairam > 0 && `${naoSairam} sem e-mail`,
			resultado.recusados.length > 0 &&
				`${resultado.recusados.length} ${resultado.recusados.length === 1 ? 'recusado' : 'recusados'}`
		]
			.filter(Boolean)
			.join(' · ')
	);
</script>

<Card class="max-sm:p-4">
	<div class="flex flex-col gap-3">
		<div class="flex items-start justify-between gap-3">
			<div class="min-w-0">
				<h2 class="text-[15px] font-semibold text-ink">Resultado do envio</h2>
				<p class="mt-0.5 text-xs text-ink-2 tabular-nums" role="status">{resumo}</p>
			</div>
			<Botao variante="ghost" class="h-11 shrink-0 px-4 sm:h-9" onclick={onfechar}>Fechar</Botao>
		</div>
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
						<p class="flex items-start gap-1.5 text-xs text-ink-2">
							<Icone nome="alerta" tamanho={14} class="mt-px shrink-0 text-danger" />
							O convite foi criado, mas o e-mail não saiu. Reenvie pela lista.
						</p>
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
