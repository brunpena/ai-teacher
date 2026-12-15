<script lang="ts">
	import { EstadoVazio } from '#componentes/ui/index.ts';

	// Mostra os tokens semânticos e a tipografia de um tema. Usado na rota /design.
	let { titulo, escuro = false }: { titulo: string; escuro?: boolean } = $props();

	const grupos: { nome: string; tokens: string[] }[] = [
		{
			nome: 'Superfícies e texto',
			tokens: ['canvas', 'surface', 'card', 'card-raised', 'line', 'muted', 'ink', 'ink-2', 'ink-3']
		},
		{
			nome: 'Ação e marca',
			tokens: [
				'primary',
				'primary-hover',
				'primary-soft',
				'primary-soft-ink',
				'primary-ink',
				'accent',
				'accent-hover',
				'accent-ink',
				'accent-soft',
				'accent-soft-ink',
				'strong',
				'strong-ink',
				'lavender-soft',
				'danger',
				'danger-ink'
			]
		},
		{
			nome: 'Gráficos',
			tokens: ['chart-1', 'chart-2', 'chart-3', 'chart-4', 'chart-base', 'chart-grid']
		}
	];
</script>

<section
	class={['rounded-shell border border-line bg-surface p-6 text-ink', escuro ? 'dark' : 'light']}
>
	<h2 class="font-display text-2xl font-bold tracking-[-0.02em]">{titulo}</h2>

	{#each grupos as grupo (grupo.nome)}
		<h3 class="mt-6 mb-3 text-[15px] font-semibold">{grupo.nome}</h3>
		<ul class="grid grid-cols-2 gap-3 sm:grid-cols-3">
			{#each grupo.tokens as token (token)}
				<li class="flex items-center gap-3 rounded-card border border-line bg-card p-3 shadow-card">
					<span
						class="size-10 shrink-0 rounded-tile border border-line"
						style:background-color="var(--{token})"
					></span>
					<code class="text-xs text-ink-2">{token}</code>
				</li>
			{/each}
		</ul>
	{/each}

	<h3 class="mt-6 mb-3 text-[15px] font-semibold">Tipografia</h3>
	<div class="space-y-3 rounded-card border border-line bg-card p-6 shadow-card">
		<p class="font-display text-[32px] leading-tight font-bold tracking-[-0.02em]">
			Aprender com quem <span class={escuro ? 'text-accent' : 'text-primary'}>entende.</span>
		</p>
		<p class="text-sm text-ink-2">Subtítulo da página, 14px, ink-2</p>
		<p class="text-[15px] font-semibold">Título de card, 15px</p>
		<p class="font-display text-[30px] font-bold tracking-[-0.02em] tabular-nums">1.284</p>
		<p class="text-xs text-ink-3">Meta e legenda, 12px, ink-3</p>
	</div>

	<h3 class="mt-6 mb-3 text-[15px] font-semibold">EstadoVazio</h3>
	<EstadoVazio
		class="min-h-56"
		titulo="Em construção"
		descricao="Esta área ainda está sendo preparada."
	/>

	<h3 class="mt-6 mb-3 text-[15px] font-semibold">Gradiente de marca</h3>
	<div class="bg-brand-gradient h-16 rounded-card"></div>
</section>
