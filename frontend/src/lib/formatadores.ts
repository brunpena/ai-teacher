// Formatadores puros para a interface em português do Brasil (RNF-15).

const numero = new Intl.NumberFormat('pt-BR');

/** Número inteiro com separador de milhar (1.284). Nulo vira travessão. */
export function formatarNumero(valor: number | null | undefined): string {
	return valor === null || valor === undefined ? '—' : numero.format(valor);
}

/** Data ISO com hora (ex.: criado_em) no fuso do navegador: 14/12/2026. */
export function formatarData(iso: string): string {
	return new Date(iso).toLocaleDateString('pt-BR', {
		day: '2-digit',
		month: '2-digit',
		year: 'numeric'
	});
}

/** Data pura AAAA-MM-DD (ex.: desde, ate do período) sem passar pelo fuso: 14/12/2026. */
export function formatarDataCurta(aaaammdd: string): string {
	const [ano, mes, dia] = aaaammdd.split('-');
	return `${dia}/${mes}/${ano}`;
}
