import { carregarAcervo } from '#lib/acervo.ts';
import type { PageLoad } from './$types';

// Provas antigas (UC-25): o acervo filtrado pelo destino "provas_antigas".
export const load: PageLoad = (event) => carregarAcervo(event);
