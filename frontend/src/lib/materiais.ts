import type { Destino, Destinos, SecaoAluno, StatusMaterial, TipoMaterial } from '#tipos/materiais.ts';

/** Extensões aceitas no envio (TIPOS_ACEITOS do backend) e o tipo de conteúdo de cada uma. */
export const MIME_POR_EXTENSAO: Record<string, string> = {
	pdf: 'application/pdf',
	txt: 'text/plain',
	md: 'text/markdown'
};

export const EXTENSOES_ACEITAS = Object.keys(MIME_POR_EXTENSAO)
	.map((ext) => `.${ext}`)
	.join(',');

/**
 * Tipo de conteúdo pela extensão: o navegador costuma mandar `.md` sem tipo, e o
 * backend confere que o tipo bate com a extensão.
 */
export function tipoDoArquivo(arquivo: File): string {
	const ext = arquivo.name.includes('.') ? (arquivo.name.split('.').pop() ?? '').toLowerCase() : '';
	return MIME_POR_EXTENSAO[ext] ?? (arquivo.type || 'application/octet-stream');
}

/** Rótulos e formatação de materiais, compartilhados pela lista e pelo envio (UC-13, UC-14). */
export const TIPOS_MATERIAL: { valor: TipoMaterial; rotulo: string }[] = [
	{ valor: 'slide', rotulo: 'Slides' },
	{ valor: 'apostila', rotulo: 'Apostila' },
	{ valor: 'lista', rotulo: 'Lista de exercícios' },
	{ valor: 'prova', rotulo: 'Prova' },
	{ valor: 'codigo', rotulo: 'Código' },
	{ valor: 'outro', rotulo: 'Outro' }
];

export const ROTULO_TIPO: Record<TipoMaterial, string> = Object.fromEntries(
	TIPOS_MATERIAL.map((t) => [t.valor, t.rotulo])
) as Record<TipoMaterial, string>;

export const ROTULO_STATUS: Record<StatusMaterial, string> = {
	pendente: 'Na fila',
	processando: 'Processando',
	pronto: 'Pronto',
	erro: 'Com erro'
};

export function formatarTamanho(bytes: number): string {
	if (bytes < 1024) return `${bytes} B`;
	const kb = bytes / 1024;
	if (kb < 1024) return `${kb.toFixed(0)} KB`;
	return `${(kb / 1024).toFixed(1).replace('.', ',')} MB`;
}

export function formatarData(iso: string): string {
	return new Date(iso).toLocaleDateString('pt-BR', {
		day: '2-digit',
		month: 'short',
		year: 'numeric'
	});
}

/** SHA-256 em hexadecimal, para o backend avisar de arquivo repetido. */
export async function calcularSha256(arquivo: File): Promise<string | null> {
	if (!globalThis.crypto?.subtle) return null;
	try {
		const hash = await crypto.subtle.digest('SHA-256', await arquivo.arrayBuffer());
		return Array.from(new Uint8Array(hash), (b) => b.toString(16).padStart(2, '0')).join('');
	} catch {
		return null;
	}
}

/**
 * Abas do acervo (UC-25). `campo` é a coluna do destino no material; `tipoPadrao`, o tipo já
 * escolhido no envio por aquela aba.
 */
export const DESTINOS: Record<
	Destino,
	{ rotulo: string; campo: keyof Destinos; descricao: string; tipoPadrao: TipoMaterial }
> = {
	tutor: {
		rotulo: 'Tutor',
		campo: 'no_tutor',
		descricao: 'O tutor lê o arquivo e usa nas respostas, com a fonte.',
		tipoPadrao: 'slide'
	},
	listas: {
		rotulo: 'Listas de exercícios',
		campo: 'em_listas',
		descricao: 'Os alunos veem e resolvem com o aivo ao lado.',
		tipoPadrao: 'lista'
	},
	acompanhamento: {
		rotulo: 'Materiais de acompanhamento',
		campo: 'em_acompanhamento',
		descricao: 'Os alunos veem e baixam para estudar.',
		tipoPadrao: 'apostila'
	},
	provas_antigas: {
		rotulo: 'Provas antigas',
		campo: 'em_provas_antigas',
		descricao: 'Seu acervo de provas. Os alunos só veem se você liberar.',
		tipoPadrao: 'prova'
	}
};

export const ORDEM_DESTINOS: Destino[] = ['tutor', 'listas', 'acompanhamento', 'provas_antigas'];

export function estaNoDestino(material: Destinos, destino: Destino): boolean {
	return material[DESTINOS[destino].campo];
}

/** Destinos de um envio feito pela aba `destino`. */
export function destinosDoEnvio(
	destino: Destino,
	ligarAoTutor: boolean,
	provaVisivel: boolean
): Destinos {
	return {
		no_tutor: destino === 'tutor' || ligarAoTutor,
		em_listas: destino === 'listas',
		em_acompanhamento: destino === 'acompanhamento',
		em_provas_antigas: destino === 'provas_antigas',
		prova_visivel_aluno: destino === 'provas_antigas' && provaVisivel
	};
}

/** Abas do aluno (UC-26), na ordem em que aparecem. */
export const SECOES_ALUNO: Record<SecaoAluno, { rotulo: string; vazio: string }> = {
	listas: {
		rotulo: 'Listas de exercícios',
		vazio: 'O professor ainda não publicou nenhuma lista.'
	},
	acompanhamento: {
		rotulo: 'Materiais de acompanhamento',
		vazio: 'O professor ainda não publicou materiais de acompanhamento.'
	},
	provas_antigas: {
		rotulo: 'Provas antigas',
		vazio: 'O professor ainda não liberou nenhuma prova antiga.'
	}
};

/** Caminho da aba do aluno para cada seção. */
export const ROTA_SECAO_ALUNO: Record<SecaoAluno, string> = {
	listas: 'listas',
	acompanhamento: 'materiais',
	provas_antigas: 'provas-antigas'
};

export function ehTexto(mime: string): boolean {
	return mime === 'text/plain' || mime === 'text/markdown';
}
