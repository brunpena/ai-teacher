import { carregarAcervo } from '#lib/acervo.ts';
import type { PageLoad } from './$types';

// Listas de exercícios (UC-25): o acervo filtrado pelo destino "listas".
export const load: PageLoad = (event) => carregarAcervo(event);
