import type { RequestEvent } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';
import { COOKIE_REFRESH, gravarTokens, limparTokens } from '#lib/server/sessao.ts';
import type {
	ConviteApi,
	ErroApi,
	MensagemResposta,
	ReenvioVerificacao,
	SessaoApi,
	TokensApi,
	TokensComDisciplina
} from '#tipos/index.ts';

/**
 * Login, refresh e logout do lado do servidor do SvelteKit. Os tokens nunca
 * chegam ao JavaScript do navegador: ficam em cookies httpOnly (RNF-01).
 */

export type ResultadoLogin =
	{ ok: true; tokens: TokensApi } | { ok: false; erro: ErroApi; status: number };

const ERRO_CONEXAO: ErroApi = {
	code: 'SEM_CONEXAO',
	message: 'Não foi possível conectar ao servidor. Tente de novo em instantes.'
};

async function lerErro(
	resposta: Response,
	mensagem422 = 'Confira o e-mail e a senha informados.'
): Promise<ErroApi> {
	try {
		const corpo = (await resposta.json()) as Partial<ErroApi>;
		if (typeof corpo.message === 'string' && typeof corpo.code === 'string') {
			return { code: corpo.code, message: corpo.message };
		}
	} catch {
		// corpo sem JSON (ex.: 422 do Pydantic ou erro do proxy)
	}
	if (resposta.status === 422) {
		return { code: 'DADOS_INVALIDOS', message: mensagem422 };
	}
	return { code: 'ERRO', message: 'Algo deu errado. Tente de novo em instantes.' };
}

function postJson(event: RequestEvent, caminho: string, corpo: unknown): Promise<Response> {
	return chamarApi(event, caminho, {
		method: 'POST',
		headers: { 'content-type': 'application/json' },
		body: JSON.stringify(corpo)
	});
}

/** UC-02: confere e-mail e senha na API e grava os cookies da sessão. */
export async function entrar(
	event: RequestEvent,
	email: string,
	senha: string
): Promise<ResultadoLogin> {
	let resposta: Response;
	try {
		resposta = await postJson(event, '/auth/login', { email, senha });
	} catch {
		return { ok: false, erro: ERRO_CONEXAO, status: 503 };
	}
	if (!resposta.ok) return { ok: false, erro: await lerErro(resposta), status: resposta.status };

	const tokens = (await resposta.json()) as TokensApi;
	gravarTokens(event, tokens);
	return { ok: true, tokens };
}

export type ResultadoConsulta =
	{ ok: true; convite: ConviteApi } | { ok: false; erro: ErroApi; status: number };

/** UC-01: consulta o convite (o token vai no corpo, nunca na URL da API). */
export async function consultarConvite(
	event: RequestEvent,
	token: string
): Promise<ResultadoConsulta> {
	let resposta: Response;
	try {
		resposta = await postJson(event, '/auth/convites/consultar', { token });
	} catch {
		return { ok: false, erro: ERRO_CONEXAO, status: 503 };
	}
	if (!resposta.ok) return { ok: false, erro: await lerErro(resposta), status: resposta.status };
	return { ok: true, convite: (await resposta.json()) as ConviteApi };
}

export interface DadosAceite {
	token: string;
	nome?: string;
	senha: string;
	aceiteTermos: boolean;
}

/** UC-01: aceita o convite e, no sucesso, grava os cookies da sessão como no login. */
export async function aceitarConvite(
	event: RequestEvent,
	dados: DadosAceite
): Promise<ResultadoLogin> {
	let resposta: Response;
	try {
		resposta = await postJson(event, '/auth/convites/aceitar', {
			token: dados.token,
			nome: dados.nome || null,
			senha: dados.senha,
			aceite_termos: dados.aceiteTermos
		});
	} catch {
		return { ok: false, erro: ERRO_CONEXAO, status: 503 };
	}
	if (!resposta.ok) {
		const erro = await lerErro(resposta, 'Confira os dados informados.');
		return { ok: false, erro, status: resposta.status };
	}

	const tokens = (await resposta.json()) as TokensApi;
	gravarTokens(event, tokens);
	return { ok: true, tokens };
}

export type ResultadoCodigo =
	{ ok: true; tokens: TokensComDisciplina } | { ok: false; erro: ErroApi; status: number };

export interface DadosEntradaCodigo {
	codigo: string;
	senhaDisciplina: string;
	email: string;
	senha: string;
	aceiteTermos: boolean;
	/** Só no cadastro (conta nova). */
	nome?: string;
}

/**
 * UC-24 / RF-44: entra na disciplina com código e senha. Com `nome`, cria a conta de aluno
 * no mesmo passo (`/auth/disciplina/cadastrar`); sem, confirma com a senha da conta
 * existente (`/auth/disciplina/entrar`). No sucesso grava os cookies como o login.
 */
export async function entrarPorCodigo(
	event: RequestEvent,
	dados: DadosEntradaCodigo
): Promise<ResultadoCodigo> {
	const cadastro = dados.nome !== undefined;
	let resposta: Response;
	try {
		resposta = await postJson(
			event,
			cadastro ? '/auth/disciplina/cadastrar' : '/auth/disciplina/entrar',
			{
				codigo: dados.codigo,
				senha_disciplina: dados.senhaDisciplina,
				email: dados.email,
				senha: dados.senha,
				aceite_termos: dados.aceiteTermos,
				...(cadastro ? { nome: dados.nome } : {})
			}
		);
	} catch {
		return { ok: false, erro: ERRO_CONEXAO, status: 503 };
	}
	if (!resposta.ok) {
		const erro = await lerErro(resposta, 'Confira os dados informados.');
		return { ok: false, erro, status: resposta.status };
	}

	const tokens = (await resposta.json()) as TokensComDisciplina;
	gravarTokens(event, tokens);
	return { ok: true, tokens };
}

/** UC-05: revoga a sessão na API (se houver) e apaga os cookies. */
export async function sair(event: RequestEvent): Promise<void> {
	const refresh = event.cookies.get(COOKIE_REFRESH);
	if (refresh) {
		await esquecerRenovacoes(refresh);
		try {
			await postJson(event, '/auth/logout', { refresh_token: refresh });
		} catch {
			// Sem conexão: os cookies saem mesmo assim; o refresh vence sozinho
		}
	}
	limparTokens(event.cookies);
}

// ---------- Refresh (RF-03) ----------

type ResultadoRenovacao =
	| { tipo: 'renovada'; tokens: TokensApi }
	| { tipo: 'encerrada' } // sessão inválida, expirada ou acesso removido: apaga os cookies
	| { tipo: 'ignorar' }; // outra requisição já renovou, ou a API está fora: não mexe nos cookies

/**
 * Requisições paralelas do mesmo navegador chegam com o mesmo refresh token.
 * Só a primeira chama a API; as outras reaproveitam o resultado por alguns
 * segundos, até o navegador receber os cookies novos.
 */
const renovacoes = new Map<string, Promise<ResultadoRenovacao>>();
const REAPROVEITAR_RENOVACAO_MS = 10_000;

async function pedirRenovacao(event: RequestEvent, refresh: string): Promise<ResultadoRenovacao> {
	let resposta: Response;
	try {
		resposta = await postJson(event, '/auth/refresh', { refresh_token: refresh });
	} catch {
		return { tipo: 'ignorar' };
	}
	if (resposta.ok) return { tipo: 'renovada', tokens: (await resposta.json()) as TokensApi };
	if (resposta.status === 401 || resposta.status === 403) {
		const erro = await lerErro(resposta);
		return erro.code === 'SESSAO_JA_RENOVADA' ? { tipo: 'ignorar' } : { tipo: 'encerrada' };
	}
	return { tipo: 'ignorar' };
}

/**
 * No logout, tira do cache as renovações que levaram a esta sessão, para um
 * refresh token antigo ainda em trânsito não reabrir a sessão encerrada.
 */
async function esquecerRenovacoes(refreshAtual: string): Promise<void> {
	renovacoes.delete(refreshAtual);
	for (const [chave, promessa] of renovacoes) {
		const resultado = await promessa;
		if (resultado.tipo === 'renovada' && resultado.tokens.refresh_token === refreshAtual) {
			renovacoes.delete(chave);
		}
	}
}

/** Troca o refresh token por um novo par, se houver um. Chamado pelo hooks.server.ts. */
export async function renovarSessao(event: RequestEvent): Promise<void> {
	const refresh = event.cookies.get(COOKIE_REFRESH);
	if (!refresh) return;

	let promessa = renovacoes.get(refresh);
	if (!promessa) {
		promessa = pedirRenovacao(event, refresh);
		renovacoes.set(refresh, promessa);
		void promessa.finally(() =>
			setTimeout(() => renovacoes.delete(refresh), REAPROVEITAR_RENOVACAO_MS)
		);
	}

	const resultado = await promessa;
	if (resultado.tipo === 'renovada') gravarTokens(event, resultado.tokens);
	else if (resultado.tipo === 'encerrada') limparTokens(event.cookies);
}

// ---------- Recuperar senha, verificar e-mail e minha conta (UC-03, RF-04, RF-05, RNF-05) ----------

export type Resultado<T> = { ok: true; dados: T } | { ok: false; erro: ErroApi; status: number };

/**
 * Chamada genérica à API para as ações de conta. Os tokens de e-mail e a senha
 * vão no corpo, nunca na URL da API. Sem corpo quando `corpo` não é enviado.
 */
async function enviar<T>(
	event: RequestEvent,
	metodo: 'GET' | 'POST',
	caminho: string,
	corpo?: unknown
): Promise<Resultado<T>> {
	let resposta: Response;
	try {
		resposta = await chamarApi(
			event,
			caminho,
			corpo === undefined
				? { method: metodo }
				: {
						method: metodo,
						headers: { 'content-type': 'application/json' },
						body: JSON.stringify(corpo)
					}
		);
	} catch {
		return { ok: false, erro: ERRO_CONEXAO, status: 503 };
	}
	if (!resposta.ok) return { ok: false, erro: await lerErro(resposta), status: resposta.status };
	return { ok: true, dados: (await resposta.json()) as T };
}

/** UC-03: pede o link de redefinição. A resposta é a mesma exista a conta ou não. */
export function esqueciSenha(
	event: RequestEvent,
	email: string
): Promise<Resultado<MensagemResposta>> {
	return enviar(event, 'POST', '/auth/senha/esqueci', { email });
}

/** UC-03: troca a senha pelo token do e-mail. A API encerra as sessões abertas. */
export function redefinirSenha(
	event: RequestEvent,
	token: string,
	senha: string
): Promise<Resultado<MensagemResposta>> {
	return enviar(event, 'POST', '/auth/senha/redefinir', { token, senha });
}

/** RF-05: confirma o e-mail pelo token do link. Não exige sessão. */
export function verificarEmail(
	event: RequestEvent,
	token: string
): Promise<Resultado<MensagemResposta>> {
	return enviar(event, 'POST', '/auth/email/verificar', { token });
}

/** RF-05: gera um link novo para o usuário logado (o anterior deixa de valer). */
export function reenviarVerificacao(event: RequestEvent): Promise<Resultado<ReenvioVerificacao>> {
	return enviar(event, 'POST', '/auth/email/reenviar-verificacao');
}

/** RNF-05: exclui a conta e as conversas. A senha atual confirma o pedido. */
export function excluirConta(
	event: RequestEvent,
	senha: string
): Promise<Resultado<MensagemResposta>> {
	return enviar(event, 'POST', '/auth/conta/excluir', { senha });
}

/** Quem está logado e em qual escola (RF-06), para a tela Minha conta. */
export function buscarSessao(event: RequestEvent): Promise<Resultado<SessaoApi>> {
	return enviar(event, 'GET', '/auth/me');
}
