<script lang="ts">
	import CardDisciplina from '#componentes/aluno/card-disciplina.svelte';
	import ModalEntrarDisciplina from '#componentes/aluno/modal-entrar-disciplina.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import { Aviso, Botao, EstadoVazio, Icone } from '#componentes/ui/index.ts';
	import { storeToast } from '#store/store-toast.svelte.ts';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();

	let modalAberto = $state(false);
</script>

<PageHeader titulo="Minhas disciplinas" subtitulo="As disciplinas em que você está matriculado.">
	{#snippet acoes()}
		<Botao variante="primario" onclick={() => (modalAberto = true)}>
			<Icone nome="mais" tamanho={18} />
			Entrar em uma disciplina
		</Botao>
	{/snippet}
</PageHeader>

{#if data.erro}
	<Aviso>{data.erro}</Aviso>
{:else if data.disciplinas.length === 0}
	<div class="flex flex-col items-center gap-5">
		<EstadoVazio
			class="w-full"
			titulo="Você ainda não está em nenhuma disciplina"
			descricao="Peça ao professor o código e a senha da disciplina e entre para conversar com o tutor."
		/>
		<Botao variante="primario" seta onclick={() => (modalAberto = true)}>
			Entrar em uma disciplina
		</Botao>
	</div>
{:else}
	<ul class="grid gap-3 sm:grid-cols-2 sm:gap-4 xl:grid-cols-3">
		{#each data.disciplinas as disciplina (disciplina.id)}
			<li class="flex"><CardDisciplina {disciplina} /></li>
		{/each}
	</ul>
{/if}

<ModalEntrarDisciplina
	bind:aberto={modalAberto}
	erro={form?.entrar?.erro ?? null}
	codigo={form?.entrar?.codigo ?? ''}
	onentrou={(nome) =>
		storeToast.sucesso(nome ? `Você entrou em ${nome}.` : 'Você entrou na disciplina.')}
/>
