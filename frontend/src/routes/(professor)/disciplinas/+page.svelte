<script lang="ts">
	import { resolve } from '$app/paths';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { Badge, Card, EstadoVazio, Icone } from '#componentes/ui/index.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
</script>

<div class="flex flex-col gap-4 md:gap-6">
	<PageHeader titulo="Disciplinas" subtitulo="As disciplinas em que você dá aula." />

	{#if data.disciplinas.length === 0}
		<EstadoVazio
			titulo="Nenhuma disciplina por aqui"
			descricao="Quando a administração da escola atribuir uma disciplina a você, ela aparece neste lugar."
		/>
	{:else}
		<ul class="grid gap-3 sm:grid-cols-2 md:gap-4 xl:grid-cols-3">
			{#each data.disciplinas as d (d.id)}
				<li>
					<a
						href={resolve('/(professor)/disciplinas/[id]', { id: d.id })}
						class="block h-full rounded-card focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-canvas focus-visible:outline-none md:focus-visible:ring-offset-surface"
					>
						<Card interativo class="flex h-full flex-col gap-4 max-sm:p-4">
							<div class="flex items-start gap-3">
								<span
									class="grid size-10 shrink-0 place-items-center rounded-tile bg-primary-soft text-primary-soft-ink"
								>
									<Icone nome="livro" tamanho={20} />
								</span>
								<div class="min-w-0">
									<h2 class="font-display text-lg leading-tight font-bold break-words text-ink">{d.nome}</h2>
									<p class="mt-0.5 text-xs text-ink-2">
										{[d.codigo, d.periodo].filter(Boolean).join(' · ') || 'Sem código ou período'}
									</p>
								</div>
							</div>
							{#if d.descricao}
								<p class="line-clamp-2 text-sm text-ink-2">{d.descricao}</p>
							{/if}
							<div class="mt-auto flex flex-wrap items-center gap-2">
								{#if d.arquivada}<Badge>Arquivada</Badge>{/if}
								{#if d.tutor_liberado}
									<Badge variante="accent">Tutor liberado</Badge>
								{:else}
									<Badge>Tutor aguardando material</Badge>
								{/if}
							</div>
						</Card>
					</a>
				</li>
			{/each}
		</ul>
	{/if}
</div>
