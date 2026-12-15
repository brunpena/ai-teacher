import { carregarAcervo } from '#lib/server/materiais.ts';
import type { PageServerLoad } from './$types';

// Materiais de acompanhamento (UC-25): o acervo filtrado pelo destino "acompanhamento".
export const load: PageServerLoad = (event) => carregarAcervo(event);
