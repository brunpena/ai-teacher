import { carregarAcervo } from '#lib/acervo.ts';
import type { PageLoad } from './$types';

// Material do tutor (UC-13, UC-14): o acervo filtrado pelo destino "tutor".
export const load: PageLoad = (event) => carregarAcervo(event);
