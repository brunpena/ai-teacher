import { exigirSessao } from '#lib/server/acesso.ts';
import type { LayoutServerLoad } from './$types';

// Conta do usuário (UC-05, RNF-05): qualquer papel logado. Sem sessão vai para o login.
export const load: LayoutServerLoad = (event) => {
	const sessao = exigirSessao(event);
	return { sessao };
};
