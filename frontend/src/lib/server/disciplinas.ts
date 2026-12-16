import type { RequestEvent } from '@sveltejs/kit';
import { pedirApi, type Resultado } from '#lib/server/api.ts';
import type { Disciplina, DisciplinaDetalhe } from '#tipos/index.ts';

/** Chamadas do servidor às disciplinas do aluno logado (UC-17, UC-24). O token vem do cookie. */

export type ResultadoDisciplinas =
	{ ok: true; disciplinas: DisciplinaDetalhe[] } | { ok: false; erro: string };

/** RF-28: disciplinas do aluno, cada uma com os professores (nome) para o card. */
export async function listarMinhasDisciplinas(event: RequestEvent): Promise<ResultadoDisciplinas> {
	const lista = await pedirApi<Disciplina[]>(event, '/disciplinas');
	if (!lista.ok) return { ok: false, erro: lista.erro.message };

	const disciplinas = await Promise.all(
		lista.dados.map(async (d): Promise<DisciplinaDetalhe> => {
			const detalhe = await pedirApi<DisciplinaDetalhe>(event, `/disciplinas/${d.id}`);
			// sem os professores o card ainda abre
			return detalhe.ok ? detalhe.dados : { ...d, professores: [] };
		})
	);
	return { ok: true, disciplinas };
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
