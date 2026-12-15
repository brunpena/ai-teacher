import { carregarAcervo } from '#lib/server/materiais.ts';
import type { PageServerLoad } from './$types';

// Provas antigas (UC-25): o acervo filtrado pelo destino "provas_antigas".
export const load: PageServerLoad = (event) => carregarAcervo(event);
