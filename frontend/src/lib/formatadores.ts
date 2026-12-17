// Formatadores puros para a interface em português do Brasil (RNF-15).
import { ErroApi } from '#lib/api-client.ts';

const numero = new Intl.NumberFormat('pt-BR');
const percentual = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 });
const diaMes = new Intl.DateTimeFormat('pt-BR', { day: '2-digit', month: '2-digit' });
const data = new Intl.DateTimeFormat('pt-BR', {
	day: '2-digit',
	month: '2-digit',
	year: 'numeric'
});
const dataComMes = new Intl.DateTimeFormat('pt-BR', {
	day: '2-digit',
	month: 'short',
	year: 'numeric'
});

/** "2026-12-14" (data pura, sem hora): lida sem passar pelo fuso, que poderia mudar o dia. */
const ehDataPura = (valor: string) => /^\d{4}-\d{2}-\d{2}$/.test(valor);

function partes(aaaammdd: string) {
	const [ano, mes, dia] = aaaammdd.split('-');
	return { ano, mes, dia };
}

/** Número inteiro com separador de milhar (1.284). Nulo vira travessão. */
export function formatarNumero(valor: number | null | undefined): string {
	return valor === null || valor === undefined ? '—' : numero.format(valor);
}

/** Fração de 0 a 1 em porcentagem inteira: 0,42 vira "42%". */
export const formatarPercentual = (fracao: number) => `${percentual.format(fracao * 100)}%`;

/** 14/12/2026. Aceita data pura (AAAA-MM-DD) ou ISO com hora (no fuso do navegador). */
export function formatarData(valor: string): string {
	if (ehDataPura(valor)) {
		const { ano, mes, dia } = partes(valor);
		return `${dia}/${mes}/${ano}`;
	}
	const d = new Date(valor);
	return Number.isNaN(d.getTime()) ? '' : data.format(d);
}

/** 14/12. Aceita data pura (AAAA-MM-DD) ou ISO com hora (no fuso do navegador). */
export function formatarDiaMes(valor: string): string {
	if (ehDataPura(valor)) {
		const { mes, dia } = partes(valor);
		return `${dia}/${mes}`;
	}
	const d = new Date(valor);
	return Number.isNaN(d.getTime()) ? '' : diaMes.format(d);
}

/** 14 de dez. de 2026. */
export const formatarDataComMes = (iso: string) => dataComMes.format(new Date(iso));

/** "1 membro", "3 membros", "1.284 membros". */
export function contar(n: number, singular: string, plural: string): string {
	return `${numero.format(n)} ${n === 1 ? singular : plural}`;
}

/**
 * Mensagem de um erro capturado de uma chamada à API. Erro que não veio da API (bug, rede
 * sem resposta tratada) vira a mensagem padrão, para não mostrar texto técnico ao usuário.
 */
export function mensagemDoErro(e: unknown, padrao = 'Algo deu errado. Tente de novo.'): string {
	return e instanceof ErroApi && e.mensagem ? e.mensagem : padrao;
}

/** "ALG-2026 · 2026/1", ou o texto de vazio quando a disciplina não tem nenhum dos dois. */
export function resumoDisciplina(d: { codigo: string | null; periodo: string | null }): string {
	return [d.codigo, d.periodo].filter(Boolean).join(' · ') || 'Sem código ou período';
}

export const ROTULO_PAPEL: Record<string, string> = {
	admin: 'Administrador',
	professor: 'Professor',
	aluno: 'Aluno'
};

export const ROTULO_STATUS_CONVITE: Record<string, string> = {
	pendente: 'Pendente',
	aceito: 'Aceito',
	expirado: 'Expirado'
};
