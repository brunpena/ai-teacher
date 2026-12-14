<script lang="ts">
	import AvaliacaoResposta from '#componentes/chat/avaliacao-resposta.svelte';
	import AvisoTeste from '#componentes/chat/aviso-teste.svelte';
	import BolhaAluno from '#componentes/chat/bolha-aluno.svelte';
	import CaixaMensagem from '#componentes/chat/caixa-mensagem.svelte';
	import ChipFonte from '#componentes/chat/chip-fonte.svelte';
	import IndicadorDigitacao from '#componentes/chat/indicador-digitacao.svelte';
	import ListaConversas from '#componentes/chat/lista-conversas.svelte';
	import RespostaTutor from '#componentes/chat/resposta-tutor.svelte';
	import type { Conversa, Fonte } from '#tipos/index.ts';
	import BotaoSair from '#componentes/auth/botao-sair.svelte';
	import ConviteIndisponivel from '#componentes/auth/convite-indisponivel.svelte';
	import MarcaAivo from '#componentes/auth/marca-aivo.svelte';
	import PainelMarca from '#componentes/auth/painel-marca.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import {
		Abas,
		AlternarTema,
		Aviso,
		Badge,
		Botao,
		BotaoIcone,
		CaixaMarcacao,
		Campo,
		Card,
		Carregando,
		Icone,
		LinhaLista,
		ListCard,
		Modal,
		StatCard,
		Toast
	} from '#componentes/ui/index.ts';
	import { CAMINHOS, type NomeIcone } from '#componentes/ui/icones.ts';
	import { ITENS_POR_PAPEL } from '#lib/navegacao.ts';
	import { storeToast } from '#store/store-toast.svelte.ts';

	// Componentes base e de acesso num tema. Usado na rota /design.
	let { titulo, escuro = false }: { titulo: string; escuro?: boolean } = $props();

	let modalAberto = $state(false);
	const icones = Object.keys(CAMINHOS) as NomeIcone[];
	// Exemplos do chat (UC-18 a UC-21, UC-15)
	let textoDemo = $state('');
	let avaliacaoDemo = $state<number | null>(1);
	const fontesDemo: Fonte[] = [
		{
			chunk_id: 1,
			material_id: 'demo-1',
			titulo: 'Aula 3 - Lógica de Programação',
			pagina: 12,
			removido: false
		},
		{ chunk_id: 2, material_id: 'demo-2', titulo: 'Apostila de Vetores', pagina: 4, removido: true }
	];
	const respostaDemo = [
		'Um laço `for` repete o bloco um número conhecido de vezes [1]:',
		'',
		'```python',
		'for i in range(3):',
		'    print(i)  # 0, 1, 2',
		'```',
		'',
		'A soma dos $n$ primeiros naturais é $$\\sum_{i=1}^{n} i = \\frac{n(n+1)}{2}$$'
	].join('\n');
	const conversasDemo: Conversa[] = [
		{
			id: 'c1',
			disciplina_id: 'd',
			titulo: 'Como funciona o laço for?',
			teste: false,
			criado_em: '2026-12-14T10:00:00Z',
			atualizado_em: '2026-12-14T10:05:00Z'
		},
		{
			id: 'c2',
			disciplina_id: 'd',
			titulo: 'Diferença entre vetor e matriz',
			teste: false,
			criado_em: '2026-12-13T15:00:00Z',
			atualizado_em: '2026-12-13T15:20:00Z'
		}
	];
	let conversaDemo = $state<string | null>('c1');

	const abas = [
		{ rotulo: 'Painel', href: '#painel' },
		{ rotulo: 'Materiais', href: '#materiais' },
		{ rotulo: 'Tutor', href: '#tutor' }
	];
</script>

<section
	class={[
		'flex flex-col gap-6 rounded-card border border-line bg-card p-6 shadow-card',
		escuro ? 'dark' : 'light'
	]}
>
	<h2 class="font-display text-xl font-bold text-ink">{titulo}</h2>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Botões</p>
		<div class="flex flex-wrap items-center gap-3">
			<Botao seta>Primário</Botao>
			<Botao variante="secundario">Secundário</Botao>
			<Botao variante="ghost">Ghost</Botao>
			<Botao carregando>Entrando…</Botao>
			<Botao href="/login" variante="secundario">Como link</Botao>
			<BotaoIcone icone="olho" rotulo="Ícone-botão" />
			<AlternarTema />
			<BotaoSair />
		</div>
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Campos e avisos</p>
		<div class="grid gap-4 sm:grid-cols-2">
			<Campo id="demo-email-{escuro}" rotulo="E-mail" placeholder="voce@escola.edu.br" />
			<Campo id="demo-senha-{escuro}" rotulo="Senha" type="password" value="segredo" />
			<Campo
				id="demo-erro-{escuro}"
				rotulo="Com erro"
				value="email-invalido"
				erro="Informe um e-mail válido."
			/>
			<CaixaMarcacao id="demo-termos-{escuro}">
				Li e aceito o termo de uso da plataforma.
			</CaixaMarcacao>
			<CaixaMarcacao id="demo-termos-erro-{escuro}" erro="Aceite o termo de uso para continuar.">
				Li e aceito o termo de uso da plataforma.
			</CaixaMarcacao>
		</div>
		<Aviso>E-mail ou senha incorretos.</Aviso>
		<Aviso tipo="info">O tutor fica visível aos alunos quando houver um material pronto.</Aviso>
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Layout: PageHeader e rail</p>
		<PageHeader titulo="Olá, Bruno!" subtitulo="Resumo das suas disciplinas.">
			{#snippet acoes()}
				<Botao seta>Nova disciplina</Botao>
			{/snippet}
		</PageHeader>
		<nav
			aria-label="Exemplo do rail"
			class="flex w-fit items-center gap-2 rounded-full border border-line bg-card p-2"
		>
			{#each ITENS_POR_PAPEL.admin as item, i (item.href)}
				<span
					class={[
						'grid size-10 place-items-center rounded-full',
						i === 0 ? 'bg-strong text-strong-ink' : 'text-ink-2'
					]}
				>
					<Icone nome={item.icone} tamanho={20} />
				</span>
			{/each}
		</nav>
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Card, StatCard e badges</p>
		<div class="grid gap-4 sm:grid-cols-2">
			<StatCard
				titulo="Perguntas respondidas"
				valor="1.284"
				icone="chat"
				variacao={{ texto: '6,8%', positiva: true }}
				meta="vs. semana anterior"
			/>
			<StatCard
				titulo="Alunos ativos"
				valor="87"
				icone="usuarios"
				tom="lavender"
				variacao={{ texto: '2,1%', positiva: false }}
			/>
			<StatCard titulo="Materiais" valor="12" icone="documento" tom="accent" meta="2 pendentes" />
			<Card interativo>
				<p class="text-[15px] font-semibold text-ink">Card interativo</p>
				<p class="mt-1 text-sm text-ink-2">A sombra aumenta no hover.</p>
			</Card>
		</div>
		<div class="flex flex-wrap items-center gap-2">
			<Badge>Neutra</Badge>
			<Badge variante="primary">Informativa</Badge>
			<Badge variante="accent">Pronto</Badge>
			<Badge variante="danger">Falhou</Badge>
		</div>
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">ListCard e abas</p>
		<ListCard titulo="Materiais recentes" subtitulo="Últimos envios" verTudoHref="#materiais">
			<LinhaLista
				titulo="Aula 3 - Lógica de Programação"
				descricao="PDF · 2,4 MB"
				icone="documento"
			>
				{#snippet fim()}
					<Badge variante="accent">Pronto</Badge>
				{/snippet}
			</LinhaLista>
			<LinhaLista titulo="Lista de exercícios 2" descricao="PDF · 640 KB" icone="documento">
				{#snippet fim()}
					<Badge variante="primary">Indexando</Badge>
				{/snippet}
			</LinhaLista>
			<LinhaLista titulo="Plano de ensino" icone="documento" href="#plano" />
		</ListCard>
		<Abas itens={abas} ativo="#painel" rotulo="Exemplo de abas" />
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Modal, toasts e carregando</p>
		<div class="flex flex-wrap items-center gap-3">
			<Botao variante="secundario" onclick={() => (modalAberto = true)}>Abrir modal</Botao>
			<Botao variante="ghost" onclick={() => storeToast.sucesso('Tutor criado com sucesso!')}>
				Disparar toast
			</Botao>
		</div>
		<Modal
			bind:aberto={modalAberto}
			titulo="Arquivar disciplina?"
			descricao="Os alunos deixam de ver o tutor."
		>
			<p class="text-sm text-ink-2">Você pode desarquivar depois.</p>
			{#snippet rodape()}
				<Botao variante="ghost" onclick={() => (modalAberto = false)}>Cancelar</Botao>
				<Botao onclick={() => (modalAberto = false)}>Arquivar</Botao>
			{/snippet}
		</Modal>
		<div class="flex flex-col gap-2">
			<Toast tipo="sucesso" mensagem="Tutor criado com sucesso!" onfechar={() => {}} />
			<Toast tipo="erro" mensagem="Não foi possível enviar o arquivo." onfechar={() => {}} />
			<Toast tipo="info" mensagem="O material está sendo indexado." />
		</div>
		<div class="grid gap-4 sm:grid-cols-2">
			<Carregando />
			<Carregando tipo="skeleton" />
		</div>
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Ícones</p>
		<ul class="grid grid-cols-[repeat(auto-fill,minmax(88px,1fr))] gap-2">
			{#each icones as nome (nome)}
				<li class="flex flex-col items-center gap-1.5 rounded-tile bg-muted p-3 text-ink">
					<Icone {nome} tamanho={20} />
					<span class="text-[11px] text-ink-3">{nome}</span>
				</li>
			{/each}
		</ul>
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Acesso</p>
		<MarcaAivo />
		<PainelMarca class="min-h-[420px]" />
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Convite indisponível</p>
		<div class="rounded-card border border-line bg-card p-6">
			<ConviteIndisponivel
				titulo="Este convite venceu"
				descricao="O prazo para aceitar o convite acabou."
			/>
		</div>
	</div>
	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Chat com o tutor</p>
		<div class="flex flex-col gap-5 rounded-card border border-line bg-card p-4">
			<BolhaAluno conteudo="Como funciona o laço for em Python?" />
			<RespostaTutor
				nomeTutor="Prof. Ana (IA)"
				conteudo={respostaDemo}
				fontes={fontesDemo}
				avaliavel
				avaliacao={avaliacaoDemo}
				onavaliar={(v: 1 | -1) => (avaliacaoDemo = v)}
			/>
			<BolhaAluno conteudo="E qual a capital da França?" />
			<RespostaTutor
				nomeTutor="Prof. Ana (IA)"
				conteudo="Não encontrei esse assunto no material da disciplina. Leve a dúvida ao professor."
				fontes={[]}
			/>
			<BolhaAluno
				conteudo="Pergunta que ficou sem resposta"
				podeTentarNovamente
				ontentarnovamente={() => {}}
			/>
			<RespostaTutor nomeTutor="Prof. Ana (IA)" conteudo="Um laço" fontes={[]} gerando />
		</div>
		<div class="flex flex-wrap items-center gap-3">
			<IndicadorDigitacao />
			<ChipFonte fonte={fontesDemo[0]} onabrir={() => {}} />
			<ChipFonte fonte={fontesDemo[1]} />
			<AvaliacaoResposta valor={-1} onavaliar={() => {}} />
		</div>
		<CaixaMensagem bind:valor={textoDemo} onenviar={() => (textoDemo = '')} />
		<CaixaMensagem gerando oncancelar={() => {}} onenviar={() => {}} />
		<CaixaMensagem desabilitado motivoDesabilitado="Limite diário atingido." onenviar={() => {}} />
		<AvisoTeste liberado={false} aviso="O tutor será liberado quando houver um material pronto." />
		<div class="max-w-xs rounded-card border border-line bg-card p-4">
			<ListaConversas
				conversas={conversasDemo}
				atualId={conversaDemo}
				onselecionar={(id: string) => (conversaDemo = id)}
				onnova={() => (conversaDemo = null)}
			/>
		</div>
	</div>
</section>
