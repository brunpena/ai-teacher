<script lang="ts">
	import Icone from './icone.svelte';

	/**
	 * Um toast (DESIGN.md, seção 7): card com borda `line`, ícone em quadrado `accent`
	 * (sucesso) ou `danger` (erro), texto `ink` e X `ink-3`.
	 */
	type TipoToast = 'sucesso' | 'erro' | 'info';

	let {
		tipo = 'sucesso',
		mensagem,
		onfechar = undefined
	}: { tipo?: TipoToast; mensagem: string; onfechar?: () => void } = $props();

	const tile: Record<TipoToast, string> = {
		sucesso: 'bg-accent text-accent-ink',
		erro: 'bg-danger text-strong-ink',
		info: 'bg-primary-soft text-primary-soft-ink'
	};
</script>

<div
	role={tipo === 'erro' ? 'alert' : 'status'}
	class="pointer-events-auto flex w-full max-w-sm items-center gap-3 rounded-tile border border-line bg-card-raised p-3 shadow-card-hover"
>
	<span class={['grid size-8 shrink-0 place-items-center rounded-lg', tile[tipo]]}>
		<Icone
			nome={tipo === 'sucesso' ? 'check' : tipo === 'erro' ? 'alerta' : 'tutor'}
			tamanho={16}
		/>
	</span>
	<p class="min-w-0 flex-1 text-sm break-words text-ink">{mensagem}</p>
	{#if onfechar}
		<button
			type="button"
			onclick={onfechar}
			aria-label="Fechar aviso"
			class="relative grid size-8 shrink-0 place-items-center rounded-full text-ink-3 transition-colors duration-150 ease-out after:absolute after:-inset-1.5 after:rounded-full hover:bg-muted hover:text-ink focus-visible:ring-2 focus-visible:ring-primary focus-visible:outline-none"
		>
			<Icone nome="fechar" tamanho={16} />
		</button>
	{/if}
</div>
