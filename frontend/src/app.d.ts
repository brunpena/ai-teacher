// See https://svelte.dev/docs/kit/types#app.d.ts
// for information about these interfaces
import type { Sessao } from '#tipos/sessao.ts';

declare global {
	namespace App {
		// interface Error {}
		interface Locals {
			/** Escola ativa, descoberta pelo subdomínio em hooks.server.ts. */
			escolaSlug: string | null;
			/** Sessão lida do access token (sem verificar a assinatura; a API confere). */
			sessao: Sessao | null;
		}
		// interface PageData {}
		// interface PageState {}
		// interface Platform {}
	}
}

export {};
