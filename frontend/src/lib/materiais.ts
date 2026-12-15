import type { StatusMaterial, TipoMaterial } from '#tipos/materiais.ts';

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
