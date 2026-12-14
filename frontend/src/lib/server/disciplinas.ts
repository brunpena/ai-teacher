import type { RequestEvent } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';
import type { Disciplina, DisciplinaDetalhe, ErroApi } from '#tipos/index.ts';

/** Chamadas do servidor às disciplinas do aluno logado (UC-17, UC-24). O token vem do cookie. */

export type ResultadoDisciplinas =
	{ ok: true; disciplinas: DisciplinaDetalhe[] } | { ok: false; erro: string };

export type ResultadoEntrada =
	{ ok: true; disciplina: Disciplina } | { ok: false; erro: ErroApi; status: number };

const MSG_ERRO = 'Algo deu errado. Tente de novo em instantes.';
const MSG_CONEXAO = 'Não foi possível conectar ao servidor. Tente de novo em instantes.';

async function lerErro(resposta: Response): Promise<ErroApi> {
	try {
		const corpo = (await resposta.json()) as Partial<ErroApi>;
		if (typeof corpo.message === 'string' && typeof corpo.code === 'string') {
			return { code: corpo.code, message: corpo.message };
		}
	} catch {
		// sem JSON (422 do Pydantic, erro do proxy)
	}
	return {
		code: resposta.status === 422 ? 'DADOS_INVALIDOS' : 'ERRO',
		message: resposta.status === 422 ? 'Confira o código e a senha informados.' : MSG_ERRO
	};
}

/** RF-28: disciplinas do aluno, cada uma com os professores (nome) para o card. */
export async function listarMinhasDisciplinas(event: RequestEvent): Promise<ResultadoDisciplinas> {
	let resposta: Response;
	try {
		resposta = await chamarApi(event, '/disciplinas');
	} catch {
		return { ok: false, erro: MSG_CONEXAO };
	}
	if (!resposta.ok) return { ok: false, erro: (await lerErro(resposta)).message };

	const lista = (await resposta.json()) as Disciplina[];
	const disciplinas = await Promise.all(
		lista.map(async (d): Promise<DisciplinaDetalhe> => {
			try {
				const detalhe = await chamarApi(event, `/disciplinas/${d.id}`);
				if (detalhe.ok) return (await detalhe.json()) as DisciplinaDetalhe;
			} catch {
				// sem os professores o card ainda abre
			}
			return { ...d, professores: [] };
		})
	);
	return { ok: true, disciplinas };
}

/** UC-24: aluno já logado entra numa disciplina com código e senha. */
export async function entrarNaDisciplina(
	event: RequestEvent,
	codigo: string,
	senha: string
): Promise<ResultadoEntrada> {
	let resposta: Response;
	try {
		resposta = await chamarApi(event, '/disciplinas/entrar', {
			method: 'POST',
			headers: { 'content-type': 'application/json' },
			body: JSON.stringify({ codigo, senha })
		});
	} catch {
		return { ok: false, erro: { code: 'SEM_CONEXAO', message: MSG_CONEXAO }, status: 503 };
	}
	if (!resposta.ok) return { ok: false, erro: await lerErro(resposta), status: resposta.status };
	return { ok: true, disciplina: (await resposta.json()) as Disciplina };
}
