/**
 * Espelha backend/app/modules/superadmin/schemas.py, que reaproveita os schemas
 * de escolas. O `/superadmin/uso` devolve o `UsoPorEscola` de estatisticas.
 */
export type { Escola, EscolaCadastrada, EscolaCadastrar, EscolaNaLista } from './escolas.ts';
export type { UsoPorEscola } from './estatisticas.ts';
