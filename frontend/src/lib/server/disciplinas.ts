import type { RequestEvent } from '@sveltejs/kit';
import { pedirApi, type Resultado } from '#lib/server/api.ts';
import type { Disciplina, DisciplinaDetalhe } from '#tipos/index.ts';

/** Chamadas do servidor às disciplinas do aluno logado (UC-17, UC-24). O token vem do cookie. */

export type ResultadoDisciplinas =
	{ ok: true; disciplinas: DisciplinaDetalhe[] } | { ok: false; erro: string };

/**
 * RF-28: disciplinas do aluno, cada uma com os professores (nome) para o card. Uma chamada só:
 * `com_professores` traz os professores na própria lista, sem um detalhe por disciplina.
 */
export async function listarMinhasDisciplinas(event: RequestEvent): Promise<ResultadoDisciplinas> {
	const lista = await pedirApi<Disciplina[]>(event, '/disciplinas?com_professores=true');
	if (!lista.ok) return { ok: false, erro: lista.erro.message };
	return {
		ok: true,
		disciplinas: lista.dados.map((d): DisciplinaDetalhe => ({
			...d,
			professores: d.professores ?? []
		}))
	};
}

/** UC-24: aluno já logado entra numa disciplina com código e senha. */
export function entrarNaDisciplina(
	event: RequestEvent,
	codigo: string,
	senha: string
): Promise<Resultado<Disciplina>> {
	return pedirApi<Disciplina>(event, '/disciplinas/entrar', {
		corpo: { codigo, senha },
		mensagem422: 'Confira o código e a senha informados.'
	});
}
