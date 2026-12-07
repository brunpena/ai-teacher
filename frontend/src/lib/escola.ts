/** Subdomínios que não são escolas. `admin` é o painel global do superadmin. */
export const SUBDOMINIOS_RESERVADOS = new Set(['www', 'admin', 'api']);

export type OrigemEscola =
	| { tipo: 'escola'; slug: string } // utfpr.aivo.app
	| { tipo: 'reservado'; subdominio: string } // admin.aivo.app
	| { tipo: 'sem-subdominio' }; // aivo.app, localhost:5173

/**
 * Lê a escola a partir do host: `utfpr.aivo.app` e `utfpr.localhost:5173`
 * viram `{ tipo: 'escola', slug: 'utfpr' }`.
 */
export function escolaDoHost(host: string, dominioBase: string): OrigemEscola {
	const semPorta = host.toLowerCase().replace(/:\d+$/, '');
	const sufixo = `.${dominioBase.toLowerCase()}`;
	if (!semPorta.endsWith(sufixo)) return { tipo: 'sem-subdominio' };

	const subdominio = semPorta.slice(0, -sufixo.length);
	if (SUBDOMINIOS_RESERVADOS.has(subdominio)) return { tipo: 'reservado', subdominio };
	if (!/^[a-z0-9-]{2,40}$/.test(subdominio)) return { tipo: 'sem-subdominio' };
	return { tipo: 'escola', slug: subdominio };
}
