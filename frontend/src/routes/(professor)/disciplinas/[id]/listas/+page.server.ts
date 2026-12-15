import { carregarAcervo } from '#lib/server/materiais.ts';
import type { PageServerLoad } from './$types';

// Listas de exercícios (UC-25): o acervo filtrado pelo destino "listas".
export const load: PageServerLoad = (event) => carregarAcervo(event);
