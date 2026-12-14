<script lang="ts">
	import BotaoSair from '#componentes/auth/botao-sair.svelte';
	import ConviteIndisponivel from '#componentes/auth/convite-indisponivel.svelte';
	import MarcaAivo from '#componentes/auth/marca-aivo.svelte';
	import PainelMarca from '#componentes/auth/painel-marca.svelte';
	import CredenciaisDisciplina from '#componentes/escola/credenciais-disciplina.svelte';
	import FormularioConvite from '#componentes/escola/formulario-convite.svelte';
	import FormularioDisciplina from '#componentes/escola/formulario-disciplina.svelte';
	import ListaConvites from '#componentes/escola/lista-convites.svelte';
	import ListaDisciplinasAdmin from '#componentes/escola/lista-disciplinas-admin.svelte';
	import ListaMembros from '#componentes/escola/lista-membros.svelte';
	import ProfessoresDaDisciplina from '#componentes/escola/professores-da-disciplina.svelte';
	import ResultadoConvites from '#componentes/escola/resultado-convites.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import {
		Abas,
		AlternarTema,
		AreaTexto,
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
		Selecao,
		StatCard,
		Toast
	} from '#componentes/ui/index.ts';
	import { CAMINHOS, type NomeIcone } from '#componentes/ui/icones.ts';
	import { ITENS_POR_PAPEL } from '#lib/navegacao.ts';
	import { storeToast } from '#store/store-toast.svelte.ts';

	// Componentes base e de acesso num tema. Usado na rota /design.
	let { titulo, escuro = false }: { titulo: string; escuro?: boolean } = $props();

	let modalAberto = $state(false);
	let credenciaisAbertas = $state(false);
	const sfx = $derived(escuro ? '-escuro' : '-claro');
	const membrosDemo = [
		{
			usuario_id: 'u1',
			nome: 'Ana Souza',
			email: 'ana@escola.edu.br',
			papel: 'professor' as const,
			ativo: true,
			criado_em: '2026-08-03T10:00:00Z'
		},
		{
			usuario_id: 'u2',
			nome: 'Carlos Lima',
			email: 'carlos@escola.edu.br',
			papel: 'aluno' as const,
			ativo: true,
			criado_em: '2026-09-12T10:00:00Z'
		},
		{
			usuario_id: 'u3',
			nome: 'Marta Reis',
			email: 'marta@escola.edu.br',
			papel: 'aluno' as const,
			ativo: false,
			criado_em: '2026-09-20T10:00:00Z'
		}
	];
	const convitesDemo = [
		{
			id: 'c1',
			email: 'novo@escola.edu.br',
			papel: 'aluno',
			expira_em: '2026-12-21T10:00:00Z',
			status: 'pendente' as const,
			criado_em: '2026-12-14T10:00:00Z',
			aceito_em: null
		},
		{
			id: 'c2',
			email: 'joao@escola.edu.br',
			papel: 'professor',
			expira_em: '2026-12-10T10:00:00Z',
			status: 'aceito' as const,
			criado_em: '2026-12-03T10:00:00Z',
			aceito_em: '2026-12-04T10:00:00Z'
		},
		{
			id: 'c3',
			email: 'antigo@escola.edu.br',
			papel: 'aluno',
			expira_em: '2026-11-20T10:00:00Z',
			status: 'expirado' as const,
			criado_em: '2026-11-13T10:00:00Z',
			aceito_em: null
		}
	];
	const resultadoDemo = {
		convidados: [
			{
				id: 'c1',
				email: 'novo@escola.edu.br',
				papel: 'aluno',
				expira_em: '2026-12-21T10:00:00Z',
				enviado: true
			}
		],
		recusados: [
			{ email: 'ana@escola.edu.br', motivo: 'ja_e_membro' as const },
			{ email: 'sem-arroba', motivo: 'email_invalido' as const }
		]
	};
	const disciplinasDemo = [
		{
			id: 'd1',
			nome: 'Lógica de Programação',
			codigo: 'LP-2027-1',
			periodo: '2027/1',
			descricao: null,
			arquivada: false,
			arquivada_em: null,
			criado_em: '2026-12-01T10:00:00Z',
			tutor_nome: null,
			tutor_liberado: false
		},
		{
			id: 'd2',
			nome: 'Cálculo I',
			codigo: null,
			periodo: '2026/2',
			descricao: null,
			arquivada: true,
			arquivada_em: '2026-12-10T10:00:00Z',
			criado_em: '2026-02-01T10:00:00Z',
			tutor_nome: null,
			tutor_liberado: false
		}
	];
	const nada = async () => true;
	const icones = Object.keys(CAMINHOS) as NomeIcone[];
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

	<div class="flex flex-col gap-4">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Área do admin da escola</p>
		<div class="grid gap-4 sm:grid-cols-2">
			<Selecao id="demo-selecao{sfx}" rotulo="Seleção">
				<option>Todos</option>
				<option>Ativos</option>
			</Selecao>
			<AreaTexto id="demo-area{sfx}" rotulo="Área de texto" dica="Uma dica abaixo do campo." />
		</div>
		<ListaMembros
			sufixoId={sfx}
			membros={membrosDemo}
			usuarioAtualId="u1"
			ondesativar={nada}
			onreativar={nada}
		/>
		<FormularioConvite sufixoId={sfx} onenviar={nada} />
		<ResultadoConvites resultado={resultadoDemo} onfechar={() => {}} />
		<ListaConvites sufixoId={sfx} convites={convitesDemo} onreenviar={() => {}} />
		<ListaDisciplinasAdmin
			sufixoId={sfx}
			disciplinas={disciplinasDemo}
			onarquivar={() => {}}
			ondesarquivar={() => {}}
		/>
		<Card>
			<FormularioDisciplina
				idBase="demo-disciplina{sfx}"
				rotuloEnviar="Criar disciplina"
				onenviar={nada}
			/>
		</Card>
		<ProfessoresDaDisciplina
			sufixoId={sfx}
			professores={[{ usuario_id: 'u1', nome: 'Ana Souza', email: 'ana@escola.edu.br' }]}
			candidatos={membrosDemo}
			onatribuir={nada}
			onremover={nada}
		/>
		<div>
			<Botao variante="secundario" onclick={() => (credenciaisAbertas = true)}>
				Ver código e senha iniciais
			</Botao>
		</div>
		<CredenciaisDisciplina
			disciplina={credenciaisAbertas
				? {
						...disciplinasDemo[0],
						professores: [],
						codigo_acesso: 'LP-2027-1',
						senha_acesso: 'k7Qp-92xd'
					}
				: null}
			onfechar={() => (credenciaisAbertas = false)}
		/>
	</div>
</section>
