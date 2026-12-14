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

// ---------- Entradas usadas pelo front ----------

/** `LoginEntrada`: enviado pelo servidor do SvelteKit (`/auth/login`). */
export interface LoginEntrada {
	email: string;
	senha: string;
}

/** `RefreshEntrada`: enviado pelo servidor do SvelteKit (`/auth/refresh` e `/auth/logout`). */
export interface RefreshEntrada {
	refresh_token: string;
}

/** `ConviteToken`: o token do convite vai no corpo, não na URL. */
export interface ConviteToken {
	token: string;
}

/** `AceitarConvite`: conta nova leva nome e aceite dos termos; conta existente só a senha. */
export interface AceitarConvite extends ConviteToken {
	nome?: string | null;
	senha: string;
	aceite_termos?: boolean;
}

/** `EsqueciSenha` (UC-03). */
export interface EsqueciSenha {
	email: string;
}

/** `TokenEmailEntrada`: token do link de verificação de e-mail (RF-05). */
export interface TokenEmailEntrada {
	token: string;
}

/** `RedefinirSenha` (UC-03). A regra de tamanho mínimo fica no backend. */
export interface RedefinirSenha extends TokenEmailEntrada {
	senha: string;
}

/** `CadastroPorCodigo` (UC-24, RF-44): visitante cria a conta de aluno com o código da disciplina. */
export interface CadastroPorCodigo {
	codigo: string;
	senha_disciplina: string;
	email: string;
	senha: string;
	aceite_termos?: boolean;
	nome: string;
}

/** `EntradaPorCodigo` (UC-24): quem já tem conta entra com a senha da própria conta. */
export interface EntradaPorCodigo {
	codigo: string;
	senha_disciplina: string;
	email: string;
	senha: string;
	aceite_termos?: boolean;
}

/** `ExcluirConta` (RNF-05): a senha atual confirma quem pede a exclusão. */
export interface ExcluirConta {
	senha: string;
}

// ---------- Respostas de ações da conta ----------

/** `MensagemOut`: respostas com só uma mensagem de texto (esqueci senha, redefinir, verificar, excluir). */
export interface MensagemResposta {
	mensagem: string;
}

/** `ReenvioOut`: `enviado` falso quer dizer que a fila de e-mail falhou e dá para pedir de novo. */
export interface ReenvioVerificacao {
	enviado: boolean;
}

/** `TokensComDisciplina`: tokens de `/auth/disciplina/*`, com a disciplina em que o aluno entrou. */
export interface TokensComDisciplina extends TokensApi {
	disciplina_id: string;
}
