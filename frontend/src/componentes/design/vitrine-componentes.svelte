<script lang="ts">
	import CardDisciplina from '#componentes/aluno/card-disciplina.svelte';
	import ModalEntrarDisciplina from '#componentes/aluno/modal-entrar-disciplina.svelte';
	import FormularioEntrarCodigo from '#componentes/auth/formulario-entrar-codigo.svelte';
	import BarChartCard from '#componentes/dashboard/bar-chart-card.svelte';
	import DonutCard from '#componentes/dashboard/donut-card.svelte';
	import AvaliacaoResposta from '#componentes/chat/avaliacao-resposta.svelte';
	import AvatarLivro from '#componentes/chat/avatar-livro.svelte';
	import AvisoTeste from '#componentes/chat/aviso-teste.svelte';
	import BolhaAluno from '#componentes/chat/bolha-aluno.svelte';
	import CaixaMensagem from '#componentes/chat/caixa-mensagem.svelte';
	import ChipFonte from '#componentes/chat/chip-fonte.svelte';
	import IndicadorDigitacao from '#componentes/chat/indicador-digitacao.svelte';
	import ListaConversas from '#componentes/chat/lista-conversas.svelte';
	import RespostaTutor from '#componentes/chat/resposta-tutor.svelte';
	import type { Conversa, EstadoAvatar, Fonte } from '#tipos/index.ts';
	import BotaoSair from '#componentes/auth/botao-sair.svelte';
	import CabecalhoAcesso from '#componentes/auth/cabecalho-acesso.svelte';
	import MolduraAcesso from '#componentes/auth/moldura-acesso.svelte';
	import ConviteIndisponivel from '#componentes/auth/convite-indisponivel.svelte';
	import MarcaAivo from '#componentes/auth/marca-aivo.svelte';
	import PainelMarca from '#componentes/auth/painel-marca.svelte';
	import CartaoAcesso from '#componentes/disciplinas/cartao-acesso.svelte';
	import FormularioTutor from '#componentes/disciplinas/formulario-tutor.svelte';
	import ListaAlunos from '#componentes/disciplinas/lista-alunos.svelte';
	import ListaEscolas from '#componentes/superadmin/lista-escolas.svelte';
	import ListaUsoEscolas from '#componentes/superadmin/lista-uso-escolas.svelte';
	import ModalCadastrarEscola from '#componentes/superadmin/modal-cadastrar-escola.svelte';
	import ResumoUso from '#componentes/superadmin/resumo-uso.svelte';
	import CredenciaisDisciplina from '#componentes/escola/credenciais-disciplina.svelte';
	import FormularioConvite from '#componentes/escola/formulario-convite.svelte';
	import FormularioDisciplina from '#componentes/escola/formulario-disciplina.svelte';
	import ListaConvites from '#componentes/escola/lista-convites.svelte';
	import ListaDisciplinasAdmin from '#componentes/escola/lista-disciplinas-admin.svelte';
	import ListaMembros from '#componentes/escola/lista-membros.svelte';
	import ProfessoresDaDisciplina from '#componentes/escola/professores-da-disciplina.svelte';
	import ResultadoConvites from '#componentes/escola/resultado-convites.svelte';
	import BarraSuperiorMobile from '#componentes/layout/barra-superior-mobile.svelte';
	import PageHeader from '#componentes/layout/page-header.svelte';
	import AreaEnvio from '#componentes/materiais/area-envio.svelte';
	import AvisoSemMaterial from '#componentes/materiais/aviso-sem-material.svelte';
	import ItemEnvio from '#componentes/materiais/item-envio.svelte';
	import ItemMaterial from '#componentes/materiais/item-material.svelte';
	import ModalRemoverMaterial from '#componentes/materiais/modal-remover-material.svelte';
	import DestinosMaterial from '#componentes/materiais/destinos-material.svelte';
	import ModalAdicionarDoAcervo from '#componentes/materiais/modal-adicionar-do-acervo.svelte';
	import ModalDestinosMaterial from '#componentes/materiais/modal-destinos-material.svelte';
	import ListaArquivos from '#componentes/aluno/lista-arquivos.svelte';
	import AvatarAivo from '#componentes/chat/avatar-aivo.svelte';
	import {
		Abas,
		type ItemAba,
		AlternarTema,
		AreaTexto,
		Aviso,
		Badge,
		Botao,
		BotaoIcone,
		CabecalhoCard,
		CaixaMarcacao,
		Campo,
		Card,
		CardLink,
		Carregando,
		EstadoVazio,
		Gaveta,
		Icone,
		LinhaLista,
		MensagemErro,
		TileIcone,
		ListCard,
		Modal,
		ModalConfirmacao,
		Selecao,
		StatCard,
		Toast
	} from '#componentes/ui/index.ts';
	import { GRUPOS_ICONES } from '#componentes/ui/icones.ts';
	import { ITENS_POR_PAPEL } from '#lib/navegacao.ts';
	import { storeToast } from '#store/store-toast.svelte.ts';
	import type { EscolaNaLista, MaterialPublicado, UsoPorEscola } from '#tipos/index.ts';

	// Componentes base e de acesso num tema. Usado na rota /design.
	let { titulo, escuro = false }: { titulo: string; escuro?: boolean } = $props();

	let modalAberto = $state(false);
	let filtroDemo = $state('ativos');
	let modalConfirmacaoAberto = $state(false);
	let gavetaAberta = $state(false);

	const tutorExemplo = {
		disciplina_id: 'exemplo',
		nome: 'Prof. Ana (IA)',
		instrucoes: 'Explique com exemplos do dia a dia e peça que o aluno tente antes.',
		nivel_ajuda: 'guiado' as const,
		nao_resolver_provas: true,
		atualizado_em: '2026-12-14T12:00:00Z',
		liberado: false,
		aviso: 'O tutor só é liberado aos alunos quando houver material pronto.'
	};
	const acessoExemplo = {
		codigo_acesso: 'LP-2027-1',
		entradas_abertas: true,
		senha_definida: true,
		senha_minimo: 6
	};
	const alunosExemplo = [
		{
			usuario_id: '1',
			nome: 'Maria Souza',
			email: 'maria@escola.br',
			entrou_em: '2026-12-01T10:00:00Z',
			ativa: true,
			removida_em: null
		},
		{
			usuario_id: '2',
			nome: 'João Lima',
			email: 'joao@escola.br',
			entrou_em: '2026-12-02T10:00:00Z',
			ativa: false,
			removida_em: '2026-12-10T10:00:00Z'
		}
	];
	let modalEntrarAberto = $state(false);
	const disciplinaExemplo = {
		id: 'exemplo',
		nome: 'Lógica de Programação',
		codigo: 'LOG-101',
		periodo: '2026/1',
		descricao: null,
		arquivada: false,
		arquivada_em: null,
		criado_em: '2026-02-01T00:00:00Z',
		tutor_nome: 'Tutor de Lógica',
		tutor_liberado: true,
		professores: [{ usuario_id: 'p1', nome: 'Ana Souza', email: null }]
	};
	let modalEscolaAberto = $state(false);

	const escolasExemplo: EscolaNaLista[] = [
		{
			id: '1',
			nome: 'Escola Alfa',
			slug: 'alfa',
			ativa: true,
			criado_em: '2026-12-01T10:00:00Z',
			admins: 1,
			convites_admin_pendentes: 0
		},
		{
			id: '2',
			nome: 'Escola Beta',
			slug: 'beta',
			ativa: false,
			criado_em: '2026-12-10T10:00:00Z',
			admins: 0,
			convites_admin_pendentes: 1
		}
	];
	const usoExemplo: UsoPorEscola = {
		dias: 30,
		desde: '2026-11-15',
		ate: '2026-12-14',
		escolas: [
			{
				escola_id: '1',
				nome: 'Escola Alfa',
				slug: 'alfa',
				tokens_entrada: 1200000,
				tokens_saida: 380000,
				alunos_ativos: 84,
				tokens_por_aluno_ativo: 19167
			},
			{
				escola_id: '2',
				nome: 'Escola Beta',
				slug: 'beta',
				tokens_entrada: 240000,
				tokens_saida: 90000,
				alunos_ativos: 12,
				tokens_por_aluno_ativo: 27500
			}
		]
	};
	let modalRemoverAberto = $state(false);
	const materialExemplo = (status: 'pendente' | 'processando' | 'pronto' | 'erro') => ({
		id: status,
		disciplina_id: 'd',
		titulo: 'Aula 3 - Lógica de Programação.pdf',
		tipo: 'slide' as const,
		status,
		erro: status === 'erro' ? 'Não foi possível ler o texto deste PDF.' : null,
		paginas: 24,
		tamanho_bytes: 2_400_000,
		mime: 'application/pdf',
		criado_em: '2026-12-14T10:00:00Z',
		processado_em: null,
		no_tutor: true,
		em_listas: status === 'pronto',
		em_acompanhamento: false,
		em_provas_antigas: status === 'erro',
		prova_visivel_aluno: false
	});
	// Acervo (UC-25 a UC-27)
	let modalDestinosAberto = $state(false);
	let modalAcervoAberto = $state(false);
	const arquivosAlunoDemo: MaterialPublicado[] = [
		{
			id: 'l1',
			disciplina_id: 'd',
			titulo: 'Lista 2 — Laços de repetição',
			tipo: 'lista',
			secoes: ['listas'],
			paginas: 3,
			tamanho_bytes: 180_000,
			mime: 'application/pdf',
			criado_em: '2026-12-14T10:00:00Z',
			tutor_conhece: true
		},
		{
			id: 'l2',
			disciplina_id: 'd',
			titulo: 'Lista 3 — Vetores',
			tipo: 'lista',
			secoes: ['listas'],
			paginas: 2,
			tamanho_bytes: 120_000,
			mime: 'application/pdf',
			criado_em: '2026-12-15T10:00:00Z',
			tutor_conhece: false
		}
	];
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
	const barrasExemplo = [3, 8, 5, 12, 9, 4, 7].map((valor, i) => ({
		rotulo: `${String(8 + i).padStart(2, '0')}/12`,
		valor
	}));
	const fatiasExemplo = [
		{ rotulo: 'Recursão', valor: 18 },
		{ rotulo: 'Vetores', valor: 12 },
		{ rotulo: 'Ponteiros', valor: 9 },
		{ rotulo: 'Laços', valor: 6 },
		{ rotulo: 'Funções', valor: 3 }
	];
	// Exemplos do chat (UC-18 a UC-21, UC-15)
	let textoDemo = $state('');
	let avaliacaoDemo = $state<number | null>(1);
	const ciclo: EstadoAvatar[] = ['inativo', 'processando', 'respondendo'];
	const nomesEstado: Record<EstadoAvatar, string> = {
		inativo: 'Inativo (fechado)',
		processando: 'Processando',
		respondendo: 'Respondendo'
	};
	let estadoAvatarDemo = $state<EstadoAvatar>('inativo');
	function proximoEstadoAvatar() {
		estadoAvatarDemo = ciclo[(ciclo.indexOf(estadoAvatarDemo) + 1) % ciclo.length];
	}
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
			material_id: null,
			criado_em: '2026-12-14T10:00:00Z',
			atualizado_em: '2026-12-14T10:05:00Z'
		},
		{
			id: 'c2',
			disciplina_id: 'd',
			titulo: 'Diferença entre vetor e matriz',
			teste: false,
			material_id: null,
			criado_em: '2026-12-13T15:00:00Z',
			atualizado_em: '2026-12-13T15:20:00Z'
		}
	];
	let conversaDemo = $state<string | null>('c1');

	const abas: ItemAba[] = [
		{ rotulo: 'Painel', href: '#painel', icone: 'painel' },
		{ rotulo: 'Materiais', href: '#materiais', icone: 'material' },
		{ rotulo: 'Listas', href: '#listas', icone: 'lista' },
		{ rotulo: 'Tutor', href: '#tutor', icone: 'tutor' }
	];
	// Mais abas do que cabem no celular: a faixa rola e a aberta vem para dentro da tela
	const abasLongas = [
		{ rotulo: 'Painel', href: '#painel' },
		{ rotulo: 'Material do tutor', href: '#material' },
		{ rotulo: 'Listas', href: '#listas' },
		{ rotulo: 'Acompanhamento', href: '#acompanhamento' },
		{ rotulo: 'Provas antigas', href: '#provas' },
		{ rotulo: 'Tutor', href: '#tutor' },
		{ rotulo: 'Acesso e alunos', href: '#acesso' }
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
			<Botao variante="perigo">Perigo</Botao>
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
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">
			Formulário: estados (dica, erro, desabilitado, somente leitura)
		</p>
		<div class="grid gap-4 sm:grid-cols-2">
			<Campo
				id="demo-dica{sfx}"
				rotulo="Com dica"
				placeholder="Nome da disciplina"
				dica="Aparece para os alunos no painel."
			/>
			<Campo id="demo-desab{sfx}" rotulo="Desabilitado" value="Não editável" disabled />
			<Campo id="demo-leitura{sfx}" rotulo="Somente leitura" value="LP-2027-1" readonly />
			<Campo
				id="demo-senha-desab{sfx}"
				rotulo="Senha desabilitada"
				type="password"
				value="segredo"
				disabled
			/>
			<Campo id="demo-numero{sfx}" rotulo="Número (sem setas)" type="number" value="42" />
			<Campo id="demo-busca{sfx}" rotulo="Busca" type="search" value="recursão" />
			<Campo id="demo-data{sfx}" rotulo="Data" type="date" value="2026-12-15" />
			<Selecao
				id="demo-selecao-erro{sfx}"
				rotulo="Seleção com erro"
				value=""
				erro="Escolha um papel."
			>
				<option value="" disabled>Escolha…</option>
				<option value="aluno">Aluno</option>
				<option value="professor">Professor</option>
			</Selecao>
			<Selecao id="demo-selecao-desab{sfx}" rotulo="Seleção desabilitada" disabled>
				<option>Ativas</option>
			</Selecao>
			<Selecao id="demo-selecao-grupo{sfx}" rotulo="Com grupos" dica="Opções agrupadas.">
				<optgroup label="2026">
					<option>2026/1</option>
					<option>2026/2</option>
				</optgroup>
				<optgroup label="2027">
					<option>2027/1</option>
				</optgroup>
			</Selecao>
			<AreaTexto
				id="demo-area-erro{sfx}"
				rotulo="Área com erro"
				value="sem-arroba"
				erro="Há um e-mail inválido na lista."
			/>
			<AreaTexto id="demo-area-desab{sfx}" rotulo="Área desabilitada" value="Texto" disabled />
			<div class="flex flex-col gap-3">
				<CaixaMarcacao id="demo-marcada{sfx}" checked>Marcada</CaixaMarcacao>
				<CaixaMarcacao id="demo-indet{sfx}" indeterminado>
					Indeterminada (parte marcada)
				</CaixaMarcacao>
				<CaixaMarcacao id="demo-desab-cx{sfx}" disabled>Desabilitada</CaixaMarcacao>
				<CaixaMarcacao id="demo-desab-cx2{sfx}" checked disabled dica="Com dica abaixo.">
					Marcada e desabilitada
				</CaixaMarcacao>
			</div>
			<div class="flex flex-col gap-1.5">
				<label for="demo-arquivo{sfx}" class="text-sm font-medium text-ink">
					Arquivo (input nativo)
				</label>
				<input id="demo-arquivo{sfx}" type="file" class="text-sm text-ink-2" />
			</div>
		</div>
		<div class="flex flex-wrap items-center gap-3">
			<Botao disabled>Desabilitado</Botao>
			<Botao variante="secundario" carregando>Salvando…</Botao>
			<BotaoIcone icone="fechar" rotulo="Ícone-botão desabilitado" disabled />
		</div>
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
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">
			Layout mobile: barra superior, bolinha e gaveta
		</p>
		<div class="rounded-card border border-line bg-canvas p-2">
			<BarraSuperiorMobile idGaveta="gaveta-demo" demonstracao />
		</div>
		<p class="text-xs text-ink-3">Toque na bolinha para abrir a gaveta de exemplo.</p>
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Card, StatCard e badges</p>
		<div class="grid gap-4 sm:grid-cols-2">
			<StatCard
				titulo="Perguntas respondidas"
				valor="1.284"
				icone="conversa"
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
			<StatCard titulo="Materiais" valor="12" icone="material" tom="accent" meta="2 pendentes" />
			<Card interativo>
				<CabecalhoCard titulo="Card interativo" subtitulo="A sombra aumenta no hover.">
					{#snippet acoes()}
						<Badge variante="primary">CabecalhoCard</Badge>
					{/snippet}
				</CabecalhoCard>
			</Card>
		</div>
		<div class="flex flex-wrap items-center gap-2">
			<Badge>Neutra</Badge>
			<Badge variante="primary">Informativa</Badge>
			<Badge variante="accent">Pronto</Badge>
			<Badge variante="danger">Falhou</Badge>
		</div>
		<EstadoVazio
			titulo="Nenhum material ainda"
			descricao="Envie o primeiro PDF da disciplina para o tutor começar a responder."
		/>
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">ListCard e abas</p>
		<ListCard titulo="Materiais recentes" subtitulo="Últimos envios" verTudoHref="#materiais">
			<LinhaLista titulo="Aula 3 - Lógica de Programação" descricao="PDF · 2,4 MB" icone="material">
				{#snippet fim()}
					<Badge variante="accent">Pronto</Badge>
				{/snippet}
			</LinhaLista>
			<LinhaLista titulo="Lista de exercícios 2" descricao="PDF · 640 KB" icone="material">
				{#snippet fim()}
					<Badge variante="primary">Indexando</Badge>
				{/snippet}
			</LinhaLista>
			<LinhaLista titulo="Plano de ensino" icone="material" href="#plano" />
		</ListCard>
		<Abas itens={abas} ativo="#painel" rotulo="Exemplo de abas" />
		<Abas
			itens={[
				{ rotulo: 'Ativos (12)', valor: 'ativos' },
				{ rotulo: 'Removidos (2)', valor: 'removidos' }
			]}
			ativo={filtroDemo}
			onselecionar={(v) => (filtroDemo = v)}
			rotulo="Abas como filtro"
			fundo="muted"
		/>
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">
			Tiles, cabeçalho de card, card-link e erro
		</p>
		<div class="flex flex-wrap items-center gap-3">
			<TileIcone icone="material" tamanho="sm" />
			<TileIcone icone="disciplina" tom="primary" />
			<TileIcone icone="convite" tom="lavender" />
			<TileIcone icone="painel" tom="accent" tamanho="lg" />
		</div>
		<div class="grid gap-4 sm:grid-cols-2">
			<Card>
				<CabecalhoCard titulo="Professores" subtitulo="2 atribuídos">
					{#snippet acoes()}
						<Badge variante="accent">Ativa</Badge>
					{/snippet}
				</CabecalhoCard>
			</Card>
			<CardLink href="#card-link" class="flex items-start gap-4">
				<TileIcone icone="usuarios" tom="primary" />
				<span class="min-w-0 flex-1">
					<span class="block text-[15px] font-semibold text-ink">Membros</span>
					<span class="mt-0.5 block text-sm text-ink-2">O card inteiro é o link.</span>
				</span>
			</CardLink>
		</div>
		<MensagemErro>O convite foi criado, mas o e-mail não saiu.</MensagemErro>
		<Abas itens={abasLongas} ativo="#acesso" rotulo="Exemplo de abas que rolam" />
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">
			Modal, gaveta, toasts e carregando
		</p>
		<div class="flex flex-wrap items-center gap-3">
			<Botao variante="secundario" onclick={() => (modalAberto = true)}>Abrir modal</Botao>
			<Botao variante="secundario" onclick={() => (modalConfirmacaoAberto = true)}>
				Abrir confirmação
			</Botao>
			<Botao variante="secundario" onclick={() => (gavetaAberta = true)}>Abrir gaveta</Botao>
			<Botao variante="ghost" onclick={() => storeToast.sucesso('Tutor criado com sucesso!')}>
				Disparar toast
			</Botao>
		</div>
		<Modal
			bind:aberto={modalAberto}
			titulo="Arquivar disciplina?"
			descricao="Os alunos deixam de ver o tutor."
			acao={{ rotulo: 'Arquivar', onclick: () => (modalAberto = false) }}
		>
			<p class="text-sm text-ink-2">Você pode desarquivar depois.</p>
		</Modal>
		<!-- ModalConfirmacao: toda ação que apaga, remove ou desativa; a confirmação é sempre `perigo` -->
		<ModalConfirmacao
			bind:aberto={modalConfirmacaoAberto}
			titulo="Remover aluno?"
			descricao="Ana Souza deixa de acessar o tutor desta disciplina."
			rotuloConfirmar="Remover aluno"
			onconfirmar={() => (modalConfirmacaoAberto = false)}
		>
			As conversas continuam guardadas. Você pode readmitir o aluno depois.
		</ModalConfirmacao>
		<!-- Gaveta: painel lateral (menu do mobile, conversas do chat); fecha pelo ✕, fundo, Esc ou arrasto -->
		<Gaveta bind:aberta={gavetaAberta} titulo="Conversas">
			<p class="text-sm text-ink-2">O conteúdo da gaveta entra aqui.</p>
		</Gaveta>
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
		<p class="text-xs text-ink-2">
			Desenhados para o aivo (docs/design/COMPONENTES.md, seção 4). Uso:
			<code class="rounded bg-muted px-1">&lt;Icone nome="disciplina" /&gt;</code>
		</p>
		{#each GRUPOS_ICONES as grupo (grupo.titulo)}
			<p class="mt-1 text-xs font-medium text-ink-2">{grupo.titulo}</p>
			<ul class="grid grid-cols-[repeat(auto-fill,minmax(88px,1fr))] gap-2">
				{#each grupo.nomes as nome (nome)}
					<li class="flex flex-col items-center gap-1.5 rounded-tile bg-muted p-3 text-ink">
						<Icone {nome} tamanho={20} />
						<span class="text-[11px] text-ink-3 select-all">{nome}</span>
					</li>
				{/each}
			</ul>
		{/each}
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Acesso</p>
		<MarcaAivo />
		<PainelMarca class="min-h-[420px]" />
		<p class="text-xs text-ink-2">CabecalhoAcesso: selo, ícone e título do card de acesso.</p>
		<div class="grid gap-4 sm:grid-cols-2">
			<div class="rounded-card border border-line bg-card p-6">
				<CabecalhoAcesso titulo="Entrar" selo="Escola Alfa">
					Use o e-mail e a senha da sua escola.
				</CabecalhoAcesso>
			</div>
			<div class="rounded-card border border-line bg-card p-6">
				<CabecalhoAcesso titulo="Conta criada!" icone="sucesso" selo="Aluno" tomSelo="neutra">
					Você já pode entrar na disciplina.
				</CabecalhoAcesso>
			</div>
			<div class="rounded-card border border-line bg-card p-6">
				<CabecalhoAcesso titulo="Verifique seu e-mail" icone="marca" />
			</div>
		</div>
		<p class="text-xs text-ink-2">
			MolduraAcesso: moldura das telas de acesso (painel de marca do lg para cima; tela cheia no
			mobile). Exemplo dentro de uma janela com rolagem.
		</p>
		<div class="h-[640px] overflow-auto rounded-card border border-line">
			<MolduraAcesso exemplo>
				<CabecalhoAcesso titulo="Entrar" selo="Escola Alfa">
					Use o e-mail e a senha da sua escola.
				</CabecalhoAcesso>
				<Campo id="demo-moldura-email{sfx}" rotulo="E-mail" placeholder="voce@escola.edu.br" />
				{#snippet rodape()}
					Ao entrar você aceita o termo de uso.
				{/snippet}
			</MolduraAcesso>
		</div>
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Área do aluno</p>
		<div class="grid gap-4 sm:grid-cols-2">
			<CardDisciplina disciplina={disciplinaExemplo} />
			<CardDisciplina
				disciplina={{ ...disciplinaExemplo, tutor_liberado: false, professores: [], periodo: null }}
			/>
		</div>
		<div>
			<Botao variante="primario" onclick={() => (modalEntrarAberto = true)}>
				Abrir modal “Entrar em uma disciplina”
			</Botao>
			<ModalEntrarDisciplina
				bind:aberto={modalEntrarAberto}
				erro="Código ou senha da disciplina incorretos."
			/>
		</div>
		<div class="rounded-card border border-line bg-card p-6">
			<FormularioEntrarCodigo
				modo="nova"
				erros={{ senha: 'A senha precisa de pelo menos 8 caracteres.' }}
			/>
		</div>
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
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">
			Disciplina: tutor, acesso e alunos
		</p>
		<FormularioTutor disciplinaId="exemplo" tutorInicial={tutorExemplo} />
		<CartaoAcesso disciplinaId="exemplo" acessoInicial={acessoExemplo} />
		<ListaAlunos disciplinaId="exemplo" alunosIniciais={alunosExemplo} />
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Painel do superadmin</p>
		<div class="flex flex-wrap items-center gap-3">
			<Botao onclick={() => (modalEscolaAberto = true)}>Cadastrar escola</Botao>
		</div>
		<ModalCadastrarEscola bind:aberto={modalEscolaAberto} />
		<ListaEscolas escolas={escolasExemplo} />
		<ResumoUso uso={usoExemplo} />
		<ListaUsoEscolas uso={usoExemplo} />
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Materiais</p>
		<AvisoSemMaterial />
		<AreaEnvio onselecionar={() => {}} />
		<ul class="divide-y divide-line rounded-card border border-line px-5">
			<ItemEnvio
				envio={{
					chave: 1,
					nome: 'Aula 4.pdf',
					tamanho: 3_100_000,
					progresso: 60,
					etapa: 'enviando',
					erro: null,
					duplicado: null
				}}
				ondescartar={() => {}}
			/>
			<ItemEnvio
				envio={{
					chave: 2,
					nome: 'Aula 5.pdf',
					tamanho: 3_100_000,
					progresso: 0,
					etapa: 'erro',
					erro: 'Arquivo acima do limite.',
					duplicado: null
				}}
				ondescartar={() => {}}
			/>
			<ItemEnvio
				envio={{
					chave: 3,
					nome: 'Lista 2.pdf',
					tamanho: 180_000,
					progresso: 0,
					etapa: 'erro',
					erro: 'Este arquivo já foi enviado nesta disciplina como "Lista 2". Deseja substituir?',
					duplicado: { materialId: 'pronto', titulo: 'Lista 2' }
				}}
				ondescartar={() => {}}
				onusarexistente={() => {}}
			/>
			{#each ['pendente', 'processando', 'pronto', 'erro'] as const as status (status)}
				<ItemMaterial
					material={materialExemplo(status)}
					atual={status === 'pronto' ? 'listas' : 'tutor'}
					onconfigurar={() => (modalDestinosAberto = true)}
					onremover={() => {}}
				/>
			{/each}
		</ul>
		<div>
			<Botao variante="secundario" onclick={() => (modalRemoverAberto = true)}>
				Abrir confirmação de remoção
			</Botao>
		</div>
		<ModalRemoverMaterial
			material={modalRemoverAberto ? materialExemplo('pronto') : null}
			onconfirmar={() => (modalRemoverAberto = false)}
			oncancelar={() => (modalRemoverAberto = false)}
		/>
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">
			Acervo: listas, acompanhamento e provas antigas
		</p>
		<div class="flex flex-wrap items-center gap-3">
			<DestinosMaterial material={materialExemplo('pronto')} />
			<DestinosMaterial material={{ ...materialExemplo('erro'), prova_visivel_aluno: true }} />
		</div>
		<div class="flex flex-wrap gap-2">
			<Botao variante="secundario" onclick={() => (modalDestinosAberto = true)}>
				Abrir "Onde aparece"
			</Botao>
			<Botao variante="secundario" onclick={() => (modalAcervoAberto = true)}>
				Abrir "Adicionar do acervo"
			</Botao>
		</div>
		<ModalDestinosMaterial
			material={modalDestinosAberto ? materialExemplo('pronto') : null}
			onsalvar={() => (modalDestinosAberto = false)}
			oncancelar={() => (modalDestinosAberto = false)}
		/>
		<ModalAdicionarDoAcervo
			bind:aberto={modalAcervoAberto}
			materiais={[materialExemplo('pendente'), materialExemplo('erro')]}
			destino="listas"
			rotuloDestino="Listas de exercícios"
			onconfirmar={async () => {}}
		/>
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Aluno: listas e o aivo</p>
		<ListaArquivos disciplinaId="d" arquivos={arquivosAlunoDemo} secao="listas" />
		<div class="flex items-center gap-4">
			<AvatarAivo />
			<AvatarAivo pensando />
			<span class="text-xs text-ink-2">
				AvatarAivo: lugar da "cara" do aivo no painel ao lado das listas.
			</span>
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
		<p class="text-xs text-ink-2">
			ListaFiltrada: base das listas abaixo (membros, convites e disciplinas). Filtros em cima,
			estado vazio com o motivo da marca, contador e linhas que empilham no mobile.
		</p>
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

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Gráficos do painel</p>
		<div class="grid gap-4 lg:grid-cols-3">
			<BarChartCard
				class="lg:col-span-2"
				titulo="Perguntas por dia"
				subtitulo="Últimos 7 dias"
				dados={barrasExemplo}
			/>
			<DonutCard titulo="Assuntos mais perguntados" dados={fatiasExemplo} />
		</div>
	</div>
	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Avatar do tutor (livro)</p>
		<div class="flex flex-wrap items-end gap-8 rounded-card border border-line bg-card p-4">
			{#each ciclo as e (e)}
				<div class="flex flex-col items-center gap-2">
					<AvatarLivro estado={e} tamanho={64} />
					<span class="text-xs text-ink-2">{nomesEstado[e]}</span>
				</div>
			{/each}
			<div class="flex flex-col items-center gap-2">
				<AvatarLivro estado={estadoAvatarDemo} tamanho={64} />
				<Botao variante="secundario" onclick={proximoEstadoAvatar}>
					{nomesEstado[estadoAvatarDemo]} → próximo
				</Botao>
			</div>
			<div class="flex items-end gap-3">
				{#each [24, 32, 48] as t (t)}<AvatarLivro tamanho={t} />{/each}
			</div>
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
