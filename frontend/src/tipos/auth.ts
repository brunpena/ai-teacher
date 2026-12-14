import type { Papel } from './sessao.ts';

/** Espelha os schemas de backend/app/modules/auth/schemas.py. */

export interface EscolaResumo {
	id: string;
	nome: string;
	slug: string;
}

export interface UsuarioApi {
	id: string;
	nome: string;
	email: string;
	email_verificado: boolean;
}

/** `SessaoOut`: quem está logado e em qual escola. */
export interface SessaoApi {
	usuario: UsuarioApi;
	escola: EscolaResumo | null;
	papel: Papel | null;
	is_superadmin: boolean;
}

/** `TokensOut`: resposta de /auth/login e /auth/refresh. */
export interface TokensApi {
	access_token: string;
	refresh_token: string;
	access_expira_em: string;
	refresh_expira_em: string;
	sessao: SessaoApi;
}

/** Corpo de erro do FastAPI (`AppError`). */
export interface ErroApi {
	code: string;
	message: string;
}

/** `ConviteInfo`: o que a tela do convite mostra (UC-01). */
export interface ConviteApi {
	escola: EscolaResumo;
	email: string;
	papel: Papel;
	expira_em: string;
	conta_existente: boolean;
}
