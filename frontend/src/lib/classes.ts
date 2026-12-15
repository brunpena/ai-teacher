import { extendTailwindMerge } from 'tailwind-merge';

/**
 * Junta classes do Tailwind e resolve conflitos: a última vence (`h-12` + `h-9` → `h-9`).
 * Os componentes de `ui/` usam para combinar as classes base com o `class` de quem os chama.
 * O tailwind-merge precisa conhecer os tokens próprios do DESIGN.md que não seguem a
 * escala padrão (raios, sombras e fontes); as cores já são reconhecidas pelo prefixo.
 */
const mesclar = extendTailwindMerge({
	extend: {
		theme: {
			radius: ['shell', 'card', 'tile'],
			shadow: ['card', 'card-hover'],
			font: ['display', 'sans']
		}
	}
});

/** Mesmo formato do `class` do Svelte: texto, lista ou objeto `{ classe: condição }`. */
function juntar(valor: unknown): string {
	if (!valor) return '';
	if (typeof valor === 'string' || typeof valor === 'number') return String(valor);
	if (Array.isArray(valor)) return valor.map(juntar).filter(Boolean).join(' ');
	return Object.entries(valor as Record<string, unknown>)
		.filter(([, ativo]) => ativo)
		.map(([nome]) => nome)
		.join(' ');
}

export function cn(...classes: unknown[]): string {
	return mesclar(juntar(classes));
}
