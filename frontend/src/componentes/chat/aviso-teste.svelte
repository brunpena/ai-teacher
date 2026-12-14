<script lang="ts">
	import Badge from '#componentes/ui/badge.svelte';
	import Icone from '#componentes/ui/icone.svelte';

	/**
	 * Faixa da área de teste do professor (UC-15, RF-24): deixa claro que a conversa é um teste,
	 * que não aparece para os alunos e não conta no painel nem no limite diário.
	 */
	let { liberado, aviso = null }: { liberado: boolean; aviso?: string | null } = $props();
</script>

<div
	role="note"
	class="flex flex-wrap items-start gap-3 rounded-tile border border-line bg-primary-soft px-4 py-3"
>
	<Icone nome="tutor" tamanho={18} class="mt-0.5 text-primary-soft-ink" />
	<div class="min-w-0 flex-1">
		<p class="text-sm font-semibold text-primary-soft-ink">Área de teste</p>
		<p class="text-xs text-primary-soft-ink">
			Converse como um aluno faria. Estas conversas não aparecem para os alunos e não contam no
			painel nem no limite diário.
		</p>
		{#if !liberado && aviso}
			<p class="mt-1 text-xs text-primary-soft-ink">{aviso}</p>
		{/if}
	</div>
	<Badge variante={liberado ? 'accent' : 'neutra'}>
		{liberado ? 'Liberado aos alunos' : 'Ainda não liberado'}
	</Badge>
</div>
