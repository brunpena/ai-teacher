/**
 * Classes compartilhadas pelos controles de formulário (Campo, Selecao, AreaTexto).
 * Um lugar só para o visual de rótulo, controle, foco, erro, desabilitado e somente leitura.
 */

/** Rótulo acima do controle. */
export const CLASSE_ROTULO = 'text-sm font-medium text-ink';

/** Texto de ajuda abaixo do controle. */
export const CLASSE_DICA = 'text-xs text-ink-2';

/**
 * Controle em `muted` com raio de tile (DESIGN.md, seção 5). Texto em 16px no mobile
 * (evita o zoom automático do iOS) e 15px do `md` para cima.
 */
export function classesControle(erro: boolean, { editavel = true } = {}): string[] {
	return [
		'w-full rounded-tile border bg-muted text-base text-ink placeholder:text-ink-3 md:text-[15px]',
		'transition-colors duration-150 ease-out',
		erro ? 'border-danger' : 'border-transparent hover:border-line',
		'focus-visible:border-primary focus-visible:bg-card focus-visible:outline-none',
		'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card',
		'disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:border-transparent',
		// `select` sempre casa com :read-only, então o estilo de somente leitura só vale para texto
		editavel &&
			'read-only:not-disabled:border-line read-only:not-disabled:bg-card read-only:not-disabled:text-ink-2'
	].filter((c): c is string => Boolean(c));
}

/** Junta os ids de dica e erro para o `aria-describedby` (ignora os vazios). */
export function idsDescricao(...ids: (string | null | undefined | false)[]): string | undefined {
	const validos = ids.filter(Boolean);
	return validos.length ? validos.join(' ') : undefined;
}

/** Atributos de acessibilidade que a MolduraCampo entrega ao controle dentro dela. */
export interface DescricaoCampo {
	describedby: string | undefined;
	invalido: true | undefined;
}
