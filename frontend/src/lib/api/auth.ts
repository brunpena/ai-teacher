import { api } from '#lib/api-client.ts';
import type {
	ConviteApi,
	ConviteToken,
	EsqueciSenha,
	MensagemResposta,
	RedefinirSenha,
	ReenvioVerificacao,
	ExcluirConta,
	SessaoApi,
	TokenEmailEntrada
} from '#tipos/index.ts';

/**
 * Conector de `/auth`, só com as rotas que o navegador chama. `login`, `refresh`,
 * `logout`, `convites/aceitar` e `disciplina/*` mexem nos cookies de sessão e são
 * chamados pelo servidor do SvelteKit (`lib/server/auth.ts`).
 */
export const authApi = {
	/** POST /auth/convites/consultar: o que a tela do convite mostra (UC-01). */
	consultarConvite: (token: string) =>
		api.post<ConviteApi>('/auth/convites/consultar', { token } satisfies ConviteToken),

	/** POST /auth/senha/esqueci: mesma resposta exista a conta ou não (UC-03). */
	esqueciSenha: (email: string) =>
		api.post<MensagemResposta>('/auth/senha/esqueci', { email } satisfies EsqueciSenha),

	/** POST /auth/senha/redefinir (UC-03). */
	redefinirSenha: (dados: RedefinirSenha) =>
		api.post<MensagemResposta>('/auth/senha/redefinir', dados),

	/** POST /auth/email/verificar (RF-05). Sem login: o link pode abrir em outro aparelho. */
	verificarEmail: (token: string) =>
		api.post<MensagemResposta>('/auth/email/verificar', { token } satisfies TokenEmailEntrada),

	/** POST /auth/email/reenviar-verificacao: precisa de sessão (RF-05). */
	reenviarVerificacao: () => api.post<ReenvioVerificacao>('/auth/email/reenviar-verificacao'),

	/** POST /auth/conta/excluir: a senha atual confirma (RNF-05). */
	excluirConta: (senha: string) =>
		api.post<MensagemResposta>('/auth/conta/excluir', { senha } satisfies ExcluirConta),

	/** GET /auth/me: quem está logado e em qual escola (RF-06). */
	sessaoAtual: () => api.get<SessaoApi>('/auth/me')
};
