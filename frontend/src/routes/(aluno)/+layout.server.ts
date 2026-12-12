import { exigirPapel } from '#lib/server/acesso.ts';
import type { LayoutServerLoad } from './$types';

// Área do papel aluno (RF-06): sem sessão vai para o login; outro papel, para a própria área.
export const load: LayoutServerLoad = (event) => {
	const sessao = exigirPapel(event, ['aluno']);
	return { sessao };
};
