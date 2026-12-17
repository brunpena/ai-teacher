/**
 * Períodos (em dias) do painel do professor (UC-16) e do uso do superadmin (RNF-11).
 * Espelha `PERIODOS_PAINEL_DIAS` (backend/app/config/limits.py): a API recusa qualquer outro valor.
 */
export const PERIODOS_PAINEL_DIAS: readonly number[] = [7, 30];
