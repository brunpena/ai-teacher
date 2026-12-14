/** Formatadores de número e data em português do Brasil (RNF-15). */

const numero = new Intl.NumberFormat('pt-BR');
const percentual = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 });
const dataHora = new Intl.DateTimeFormat('pt-BR', { day: '2-digit', month: '2-digit' });

export const formatarNumero = (n: number) => numero.format(n);
export const formatarPercentual = (fracao: number) => `${percentual.format(fracao * 100)}%`;

/** "2026-12-14" vira "14/12" sem passar por fuso horário. */
export function formatarDiaCurto(dia: string): string {
	const [, mes, d] = dia.slice(0, 10).split('-');
	return `${d}/${mes}`;
}

/** Data ISO com hora vira "14/12". */
export function formatarDataCurta(iso: string): string {
	const data = new Date(iso);
	return Number.isNaN(data.getTime()) ? '' : dataHora.format(data);
}
