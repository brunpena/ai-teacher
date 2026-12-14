import { fail } from '@sveltejs/kit';
import { reenviarVerificacao, verificarEmail } from '#lib/server/auth.ts';
import type { Actions, PageServerLoad } from './$types';

// RF-05: o link é confirmado ao abrir a página (o token vai no corpo da chamada à API).
export const load: PageServerLoad = async (event) => {
	event.setHeaders({ 'cache-control': 'no-store', 'x-robots-tag': 'noindex' });

	const resultado = await verificarEmail(event, event.params.token);
	const logado = event.locals.sessao !== null;
	if (resultado.ok)
		return { confirmado: true, erro: null, logado, mensagem: resultado.dados.mensagem };
	return { confirmado: false, erro: resultado.erro.message, logado, mensagem: null };
};

export const actions: Actions = {
	// Só para quem está logado: pede um link novo (o anterior deixa de valer)
	reenviar: async (event) => {
		if (!event.locals.sessao) {
			return fail(401, { erro: 'Entre na sua conta para pedir um novo link.' });
		}
		const resultado = await reenviarVerificacao(event);
		if (!resultado.ok) return fail(resultado.status, { erro: resultado.erro.message });
		if (!resultado.dados.enviado) {
			return fail(503, { erro: 'Não foi possível enviar agora. Tente de novo em instantes.' });
		}
		return { reenviado: true };
	}
};
