/**
 * Ícones do aivo: desenhados para este projeto, sem biblioteca externa.
 * Regras completas em docs/design/COMPONENTES.md (seção 4). Resumo:
 * - Grade de 24px, desenho dentro da área de 20px (2px de respiro em cada lado).
 * - Só traço (1.75px, pontas e junções redondas), sem preenchimento. A exceção é `marca` (✦).
 * - Cor sempre pelo `currentColor`: o token vem da classe de quem usa (`text-ink-2`...).
 * - Um conceito, um ícone: o nome é o conceito (`disciplina`, `prova`), não o desenho
 *   (`livro`, `prancheta`). Dois conceitos nunca dividem o mesmo ícone.
 */

/** Conceitos do produto: navegação, abas e KPIs. O mesmo conceito usa o mesmo ícone em toda tela. */
const DOMINIO = {
	/** Disciplina (caderno com espiral). */
	disciplina:
		'M7 3h11a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H7a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1ZM4 7.5h4M4 12h4M4 16.5h4M11 8h5M11 11.5h3',
	/** O tutor da disciplina (livro com o ✦, eco do avatar). */
	tutor:
		'M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5v-16ZM4 21.5A2.5 2.5 0 0 1 6.5 19H20M13 6.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9.9-2.6Z',
	/** Testar o tutor antes de liberar (frasco). */
	testar:
		'M9 3h6M10 3v6l-5.4 9.4A1.7 1.7 0 0 0 6.1 21h11.8a1.7 1.7 0 0 0 1.5-2.6L14 9V3M7.2 15h9.6',
	/** Arquivo do acervo da disciplina (página com dobra). */
	material:
		'M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5ZM14 3v5h5M9 13h6M9 17h4',
	/** Lista de exercícios (checklist). */
	lista: 'M10 6h10M10 12h10M10 18h10M4 6l1.2 1.2L7.5 5M4 12l1.2 1.2L7.5 11M4 18l1.2 1.2L7.5 17',
	/** Prova antiga (prancheta). */
	prova:
		'M10 3h4a1 1 0 0 1 1 1v2H9V4a1 1 0 0 1 1-1ZM9 4.5H7a2 2 0 0 0-2 2V19a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V6.5a2 2 0 0 0-2-2h-2M9 12h6M9 16h4',
	/** Material de acompanhamento da aula (pasta). */
	acompanhamento:
		'M3 7a2 2 0 0 1 2-2h4l2 2.5h8a2 2 0 0 1 2 2V18a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7ZM3 11h18',
	/** Fonte citada numa resposta (marcador de página). RN-05. */
	fonte: 'M7 3h10a1 1 0 0 1 1 1v17l-6-3.8L6 21V4a1 1 0 0 1 1-1Z',
	/** Resposta sem fonte no material (marcador cortado). */
	'sem-fonte': 'M7 3h10a1 1 0 0 1 1 1v17l-6-3.8L6 21V4a1 1 0 0 1 1-1ZM3.5 4.5l17 15',
	/** Conversa com o tutor, perguntas. */
	conversa: 'M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12Z',
	/** Painel com números (barras). */
	painel: 'M3 20h18M6.5 16v-5M11.5 16V6M16.5 16v-8',
	/** Uso e custo de IA (medidor). */
	uso: 'M3 18a9 9 0 0 1 18 0M12 18l4-5M12 9v1.5M6.6 11.6l1 1M17.4 11.6l-1 1',
	/** Código e senha de acesso da disciplina (chave). */
	acesso: 'M15 9a4 4 0 1 1-3.9 3.1L4 19.2V21h2v-1.5h1.5V18H9l2.2-2.2A4 4 0 0 1 15 9Z',
	/** Escola (capelo). */
	escola: 'M2 9l10-5 10 5-10 5L2 9ZM6 11.5V16c0 1.5 2.7 3 6 3s6-1.5 6-3v-4.5M22 9v6',
	/** Membros da escola, turma, alunos ativos. */
	usuarios:
		'M16 20v-1.5a3.5 3.5 0 0 0-3.5-3.5h-5A3.5 3.5 0 0 0 4 18.5V20M10 12a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7ZM20 20v-1.5a3.5 3.5 0 0 0-2.5-3.3M15.5 5.2a3.5 3.5 0 0 1 0 6.6',
	/** A conta de quem está logado, o autor de uma mensagem. */
	usuario: 'M19 20v-1.5a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4V20M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8Z',
	/** Convite por e-mail. */
	convite: 'M4 5h16a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1ZM3 7l9 6 9-6',
	/** Em quais seções um material aparece (camadas). */
	destinos: 'M12 3l9 4.5-9 4.5-9-4.5L12 3ZM3 12l9 4.5 9-4.5M3 16.5l9 4.5 9-4.5'
} as const;

/** Ações: o nome é o verbo. */
const ACOES = {
	mais: 'M12 5v14M5 12h14',
	menos: 'M6 12h12',
	fechar: 'M6 6l12 12M18 6L6 18',
	check: 'M5 12.5l4.5 4.5L19 7.5',
	enviar: 'M12 19V5M6 11l6-6 6 6',
	parar: 'M8 8h8v8H8z',
	'enviar-arquivo': 'M12 15V4M7 9l5-5 5 5M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3',
	baixar: 'M12 4v11M7 10l5 5 5-5M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3',
	copiar:
		'M10 9h9a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1h-9a1 1 0 0 1-1-1v-9a1 1 0 0 1 1-1ZM15 9V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v9a1 1 0 0 0 1 1h4',
	remover:
		'M4 7h16M10 3h4M6 7l.9 12.6A1.5 1.5 0 0 0 8.4 21h7.2a1.5 1.5 0 0 0 1.5-1.4L18 7M10 11v6M14 11v6',
	recarregar: 'M20 11a8 8 0 1 0-2.3 5.7M20 4v7h-7',
	sair: 'M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3M10 16l-4-4 4-4M6 12h10',
	'polegar-cima':
		'M7 11v9H4v-9h3ZM7 11l4-8a2 2 0 0 1 2 2v4h5.5a2 2 0 0 1 2 2.3l-1.2 7A2 2 0 0 1 17.3 20H7',
	'polegar-baixo':
		'M17 13V4h3v9h-3ZM17 13l-4 8a2 2 0 0 1-2-2v-4H5.5a2 2 0 0 1-2-2.3l1.2-7A2 2 0 0 1 6.7 4H17'
} as const;

/** Interface: direção, menus e estados. */
const INTERFACE = {
	menu: 'M4 7h16M4 12h16M4 17h10',
	'seta-direita': 'M5 12h14M13 6l6 6-6 6',
	'seta-esquerda': 'M19 12H5M11 6l-6 6 6 6',
	'seta-cima-direita': 'M7 17L17 7M8 7h9v9',
	'chevron-baixo': 'M6 9l6 6 6-6',
	olho: 'M2.5 12s3.5-7 9.5-7 9.5 7 9.5 7-3.5 7-9.5 7-9.5-7-9.5-7ZM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z',
	'olho-fechado':
		'M3 3l18 18M10.6 5.1A9.7 9.7 0 0 1 12 5c6 0 9.5 7 9.5 7a17 17 0 0 1-2.6 3.6M6.6 6.6C3.9 8.3 2.5 12 2.5 12s3.5 7 9.5 7c1.9 0 3.5-.7 4.9-1.6M9.9 9.9a3 3 0 0 0 4.2 4.2',
	sol: 'M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4',
	lua: 'M20.5 14.5A8.5 8.5 0 0 1 9.5 3.5a8.5 8.5 0 1 0 11 11Z',
	info: 'M12 11v5M12 7.5v.5M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z',
	alerta: 'M12 8v5M12 16.5v.5M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z'
} as const;

/** Marca: o ✦ do símbolo aivo, preenchido. Só onde o DESIGN.md permite o motivo (seção 7). */
const MARCA = {
	marca: 'M12 2Q13.2 10.8 22 12Q13.2 13.2 12 22Q10.8 13.2 2 12Q10.8 10.8 12 2Z'
} as const;

export const CAMINHOS = { ...DOMINIO, ...ACOES, ...INTERFACE, ...MARCA } as const;

export type NomeIcone = keyof typeof CAMINHOS;

/** Ícones desenhados com preenchimento em vez de traço. */
export const PREENCHIDOS: ReadonlySet<NomeIcone> = new Set<NomeIcone>(['marca']);

/** Grupos na ordem da vitrine da rota /design. */
export const GRUPOS_ICONES: { titulo: string; nomes: NomeIcone[] }[] = [
	{ titulo: 'Conceitos do produto', nomes: Object.keys(DOMINIO) as NomeIcone[] },
	{ titulo: 'Ações', nomes: Object.keys(ACOES) as NomeIcone[] },
	{ titulo: 'Interface', nomes: Object.keys(INTERFACE) as NomeIcone[] },
	{ titulo: 'Marca', nomes: Object.keys(MARCA) as NomeIcone[] }
];
