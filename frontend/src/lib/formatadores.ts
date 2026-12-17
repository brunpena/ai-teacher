/**
 * Formatadores puros de número, data e tamanho em português do Brasil (RNF-15).
 * Único lugar que formata para a tela: não crie `Intl` ou `toLocale*` em componente.
 *
 * Convenção dos nomes de data:
 * - sem sufixo: recebe data ISO com hora (ex.: `criado_em`) e mostra no fuso do navegador;
 * - `...DoDia`: recebe data pura `AAAA-MM-DD` (ex.: `desde`, `ate`, dia do gráfico) e não
 *   passa pelo fuso, para o dia não voltar um.
 */

const numero = new Intl.NumberFormat('pt-BR');
const percentual = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 0 });

const data = new Intl.DateTimeFormat('pt-BR', {
	day: '2-digit',
	month: '2-digit',
	year: 'numeric'
});
const diaMes = new Intl.DateTimeFormat('pt-BR', { day: '2-digit', month: '2-digit' });
const dataAbreviada = new Intl.DateTimeFormat('pt-BR', {
	day: '2-digit',
	month: 'short',
	year: 'numeric'
});
const dataHoraAbreviada = new Intl.DateTimeFormat('pt-BR', {
	day: '2-digit',
	month: 'short',
	hour: '2-digit',
	minute: '2-digit'
});
const dataHoraPorExtenso = new Intl.DateTimeFormat('pt-BR', {
	dateStyle: 'long',
	timeStyle: 'short'
});

// ---------- Números ----------

/** Inteiro com separador de milhar: 1.284. Nulo vira travessão. */
export function formatarNumero(valor: number | null | undefined): string {
	return valor === null || valor === undefined ? '—' : numero.format(valor);
}

/** Quantidade com a palavra no singular ou no plural: "1 membro", "1.284 membros". */
export function formatarContagem(quantidade: number, singular: string, plural: string): string {
	return `${numero.format(quantidade)} ${quantidade === 1 ? singular : plural}`;
}

/** Fração de 0 a 1 como porcentagem inteira: 0,42 → "42%". */
export function formatarPercentual(fracao: number): string {
	return `${percentual.format(fracao * 100)}%`;
}

/** Tamanho de arquivo: 512 B, 300 KB, 1,4 MB. */
export function formatarTamanho(bytes: number): string {
	if (bytes < 1024) return `${bytes} B`;
	const kb = bytes / 1024;
	if (kb < 1024) return `${kb.toFixed(0)} KB`;
	return `${(kb / 1024).toFixed(1).replace('.', ',')} MB`;
}

// ---------- Datas ISO com hora (fuso do navegador) ----------

const ehDataPura = (valor: string) => /^\d{4}-\d{2}-\d{2}$/.test(valor);

function comData(iso: string, formato: Intl.DateTimeFormat): string {
	const valor = new Date(iso);
	return Number.isNaN(valor.getTime()) ? '' : formato.format(valor);
}

/** 14/12/2026. Data pura (AAAA-MM-DD) não passa pelo fuso (vai para `formatarDataDoDia`). */
export const formatarData = (valor: string) =>
	ehDataPura(valor) ? formatarDataDoDia(valor) : comData(valor, data);

/** 14/12. Data pura (AAAA-MM-DD) não passa pelo fuso (vai para `formatarDiaMesDoDia`). */
export const formatarDiaMes = (valor: string) =>
	ehDataPura(valor) ? formatarDiaMesDoDia(valor) : comData(valor, diaMes);

/** 14 de dez. de 2026 */
export const formatarDataAbreviada = (iso: string) => comData(iso, dataAbreviada);

/** 14 de dez., 10:30 */
export const formatarDataHoraAbreviada = (iso: string) => comData(iso, dataHoraAbreviada);

/** 14 de dezembro de 2026 às 10:30 */
export const formatarDataHoraPorExtenso = (iso: string) => comData(iso, dataHoraPorExtenso);

// ---------- Datas puras AAAA-MM-DD (sem fuso) ----------

/** "2026-12-14" → 14/12/2026 */
export function formatarDataDoDia(dia: string): string {
	const [ano, mes, d] = dia.slice(0, 10).split('-');
	return `${d}/${mes}/${ano}`;
}

/** "2026-12-14" → 14/12 */
export function formatarDiaMesDoDia(dia: string): string {
	const [, mes, d] = dia.slice(0, 10).split('-');
	return `${d}/${mes}`;
}

// ---------- Rótulos ----------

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
