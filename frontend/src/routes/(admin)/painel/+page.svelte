<script lang="ts">
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { Card, Icone, StatCard } from '#componentes/ui/index.ts';
	import type { NomeIcone } from '#componentes/ui/icones.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	const atalhos: { titulo: string; descricao: string; href: string; icone: NomeIcone }[] = [
		{
			titulo: 'Membros',
			descricao: 'Veja, desative e reative professores e alunos.',
			href: '/escola/membros',
			icone: 'usuarios'
		},
		{
			titulo: 'Convites',
			descricao: 'Convide por e-mail e reenvie convites.',
			href: '/escola/convites',
			icone: 'envelope'
		},
		{
			titulo: 'Disciplinas',
			descricao: 'Crie disciplinas e atribua professores.',
			href: '/escola/disciplinas',
			icone: 'livro'
		}
	];
</script>

<PageHeader titulo="Painel da escola" subtitulo="Uma visão geral de quem e do que há na escola." />

<!-- Só contagens: nada aqui identifica um aluno (RN-08). No mobile, o primeiro KPI ocupa a
     linha toda e os outros dois dividem a seguinte (MOBILE.md, seção 5). -->
<div class="grid grid-cols-2 gap-3 md:gap-4 xl:grid-cols-3">
	<StatCard
		class="col-span-2 max-sm:p-4 xl:col-span-1"
		titulo="Membros ativos"
		valor={data.membrosAtivos}
		icone="usuarios"
		meta="{data.professores} professores · {data.alunos} alunos"
	/>
	<StatCard
		class="max-sm:p-4"
		titulo="Convites pendentes"
		valor={data.convitesPendentes}
		icone="envelope"
		tom="lavender"
		meta="aguardando aceite"
	/>
	<StatCard
		class="max-sm:p-4"
		titulo="Disciplinas ativas"
		valor={data.disciplinasAtivas}
		icone="livro"
		tom="accent"
	/>
</div>

<ul class="grid gap-3 md:gap-4 lg:grid-cols-3" aria-label="Atalhos da administração">
	{#each atalhos as a (a.href)}
		<li>
			<a
				href={a.href}
				class="block rounded-card focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-surface focus-visible:outline-none"
			>
				<Card interativo class="flex h-full items-start gap-4 max-sm:p-4">
					<span
						class="grid size-10 shrink-0 place-items-center rounded-tile bg-primary-soft text-primary-soft-ink"
					>
						<Icone nome={a.icone} tamanho={20} />
					</span>
					<span class="min-w-0 flex-1">
						<span class="block text-[15px] font-semibold text-ink">{a.titulo}</span>
						<span class="mt-0.5 block text-sm text-ink-2">{a.descricao}</span>
					</span>
					<Icone nome="seta-direita" tamanho={18} class="mt-2 shrink-0 text-ink-3" />
				</Card>
			</a>
		</li>
	{/each}
</ul>
