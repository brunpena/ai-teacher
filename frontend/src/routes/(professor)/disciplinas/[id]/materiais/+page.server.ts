import { carregarAcervo } from '#lib/server/materiais.ts';
import type { PageServerLoad } from './$types';

// Material do tutor (UC-13, UC-14): o acervo filtrado pelo destino "tutor".
export const load: PageServerLoad = (event) => carregarAcervo(event);
