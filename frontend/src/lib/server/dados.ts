import { error, type RequestEvent } from '@sveltejs/kit';
import { chamarApi } from '#lib/server/api.ts';

/** GET ao FastAPI para a carga inicial de uma página (`+page.server.ts`). Falha vira erro da página. */
export async function lerDaApi<T>(event: RequestEvent, caminho: string): Promise<T> {
	const resposta = await chamarApi(event, caminho, { headers: { accept: 'application/json' } });
	if (!resposta.ok) {
		let mensagem = 'Não foi possível carregar esta página.';
		try {
			const corpo = (await resposta.json()) as { message?: string; detail?: unknown };
			if (typeof corpo.message === 'string') mensagem = corpo.message;
			else if (typeof corpo.detail === 'string') mensagem = corpo.detail;
		} catch {
			// corpo sem JSON: mantém a mensagem padrão
		}
		error(resposta.status, mensagem);
	}
	return (await resposta.json()) as T;
}
