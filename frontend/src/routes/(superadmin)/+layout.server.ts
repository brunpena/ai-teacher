import { exigirSuperadmin } from '#lib/server/acesso.ts';
import type { LayoutServerLoad } from './$types';

// Painel global do superadmin (admin.aivo.app). Só a flag is_superadmin entra.
export const load: LayoutServerLoad = (event) => {
	const sessao = exigirSuperadmin(event);
	return { sessao };
};
