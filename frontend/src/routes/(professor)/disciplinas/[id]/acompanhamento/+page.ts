import { carregarAcervo } from '#lib/acervo.ts';
import type { PageLoad } from './$types';

// Materiais de acompanhamento (UC-25): o acervo filtrado pelo destino "acompanhamento".
export const load: PageLoad = (event) => carregarAcervo(event);
