/** Traços em grade de 24px, cor pelo `currentColor` (o token vem da classe do pai). */
export const CAMINHOS = {
	'seta-direita': 'M5 12h14M13 6l6 6-6 6',
	'chevron-baixo': 'M6 9l6 6 6-6',
	olho: 'M2.5 12s3.5-7 9.5-7 9.5 7 9.5 7-3.5 7-9.5 7-9.5-7-9.5-7ZM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z',
	'olho-fechado':
		'M3 3l18 18M10.6 5.1A9.7 9.7 0 0 1 12 5c6 0 9.5 7 9.5 7a17 17 0 0 1-2.6 3.6M6.6 6.6C3.9 8.3 2.5 12 2.5 12s3.5 7 9.5 7c1.9 0 3.5-.7 4.9-1.6M9.9 9.9a3 3 0 0 0 4.2 4.2',
	sol: 'M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4',
	lua: 'M20.5 14.5A8.5 8.5 0 0 1 9.5 3.5a8.5 8.5 0 1 0 11 11Z',
	alerta: 'M12 8v5M12 16.5v.5M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z',
	sair: 'M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3M10 16l-4-4 4-4M6 12h10',
	livro:
		'M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5v-16ZM4 21.5A2.5 2.5 0 0 1 6.5 19H20',
	upload: 'M12 16V4M7 9l5-5 5 5M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3',
	documento:
		'M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5ZM14 3v5h5M9 13h6M9 17h6',
	chat: 'M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12Z',
	grafico: 'M4 20V10M10 20V4M16 20v-7M22 20H2',
	usuarios:
		'M16 20v-1.5a3.5 3.5 0 0 0-3.5-3.5h-5A3.5 3.5 0 0 0 4 18.5V20M10 12a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7ZM20 20v-1.5a3.5 3.5 0 0 0-2.5-3.3M15.5 5.2a3.5 3.5 0 0 1 0 6.6',
	usuario: 'M19 20v-1.5a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4V20M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8Z',
	escola: 'M2 9l10-5 10 5-10 5L2 9ZM6 11.5V16c0 1.5 2.7 3 6 3s6-1.5 6-3v-4.5M22 9v6',
	configuracoes: 'M4 6h10M18 6h2M4 12h2M10 12h10M4 18h12M20 18h0M14 4v4M8 10v4M18 16v4',
	chave: 'M15 9a4 4 0 1 1-3.9 3.1L4 19.2V21h2v-1.5h1.5V18H9l2.2-2.2A4 4 0 0 1 15 9Z',
	tutor: 'M12 3l1.9 5.6 5.6 1.9-5.6 1.9L12 18l-1.9-5.6-5.6-1.9 5.6-1.9L12 3ZM19 17v4M17 19h4',
	casa: 'M4 11l8-7 8 7v8a1 1 0 0 1-1 1h-4v-6H9v6H5a1 1 0 0 1-1-1v-8Z',
	fechar: 'M6 6l12 12M18 6L6 18',
	check: 'M5 12.5l4.5 4.5L19 7.5',
	menos: 'M6 12h12',
	envelope: 'M4 5h16a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1ZM3 7l9 6 9-6',
	mais: 'M12 5v14M5 12h14',
	reticencias: 'M5 12h.01M12 12h.01M19 12h.01',
	'seta-cima-direita': 'M7 17L17 7M8 7h9v9',
	enviar: 'M12 19V5M6 11l6-6 6 6',
	parar: 'M8 8h8v8H8z',
	'polegar-cima':
		'M7 11v9H4v-9h3ZM7 11l4-8a2 2 0 0 1 2 2v4h5.5a2 2 0 0 1 2 2.3l-1.2 7A2 2 0 0 1 17.3 20H7',
	'polegar-baixo':
		'M17 13V4h3v9h-3ZM17 13l-4 8a2 2 0 0 1-2-2v-4H5.5a2 2 0 0 1-2-2.3l1.2-7A2 2 0 0 1 6.7 4H17',
	menu: 'M4 7h16M4 12h16M4 17h10',
	recarregar: 'M20 11a8 8 0 1 0-2.3 5.7M20 4v7h-7'
} as const;

export type NomeIcone = keyof typeof CAMINHOS;
