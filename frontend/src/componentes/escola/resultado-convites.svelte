<script lang="ts">
	import { Badge, Botao, Card } from '#componentes/ui/index.ts';
	import type { ConvitesCriados, MotivoRecusa } from '#tipos/index.ts';

	/** Resultado por e-mail de um envio de convites, como o backend devolveu (UC-08). */
	let { resultado, onfechar }: { resultado: ConvitesCriados; onfechar: () => void } = $props();

	const motivos: Record<MotivoRecusa, string> = {
		email_invalido: 'E-mail inválido',
		ja_e_membro: 'Já é membro da escola',
		convite_pendente: 'Já tem convite pendente'
	};
</script>

<Card>
	<div class="flex flex-col gap-4">
		<div class="flex items-start justify-between gap-3">
			<h2 class="text-[15px] font-semibold text-ink">Resultado do envio</h2>
			<Botao variante="ghost" class="h-9 px-4" onclick={onfechar}>Fechar</Botao>
		</div>
		<ul class="divide-y divide-line" aria-label="Resultado por e-mail">
			{#each resultado.convidados as c (c.id)}
				<li class="flex flex-wrap items-center justify-between gap-2 py-3">
					<span class="min-w-0 truncate text-sm text-ink">{c.email}</span>
					{#if c.enviado}
						<Badge variante="accent">Enviado</Badge>
					{:else}
						<Badge variante="danger">Convite criado, e-mail não saiu: reenvie na lista</Badge>
					{/if}
				</li>
			{/each}
			{#each resultado.recusados as r (r.email)}
				<li class="flex flex-wrap items-center justify-between gap-2 py-3">
					<span class="min-w-0 truncate text-sm text-ink">{r.email}</span>
					<Badge variante="neutra">{motivos[r.motivo] ?? r.motivo}</Badge>
				</li>
			{/each}
		</ul>
	</div>
</Card>
