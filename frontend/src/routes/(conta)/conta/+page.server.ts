import { fail, redirect } from '@sveltejs/kit';
import { buscarSessao, excluirConta, reenviarVerificacao } from '#lib/server/auth.ts';
import { limparTokens } from '#lib/server/sessao.ts';
import type { Actions, PageServerLoad } from './$types';

function texto(dados: FormData, nome: string): string {
	const valor = dados.get(nome);
	return typeof valor === 'string' ? valor : '';
}

export const load: PageServerLoad = async (event) => {
	event.setHeaders({ 'cache-control': 'no-store' });
	const resultado = await buscarSessao(event);
	if (!resultado.ok) {
		// Sessão expirada na API: volta ao login e depois para a conta
		if (resultado.status === 401) redirect(303, `/login?voltar=${encodeURIComponent('/conta')}`);
		return { conta: null, erro: resultado.erro.message };
	}
	return { conta: resultado.dados, erro: null };
};

export const actions: Actions = {
	// RNF-05: a senha atual confirma o pedido. Em sucesso, a API encerra as sessões e o front apaga os cookies.
	excluir: async (event) => {
		const dados = await event.request.formData();
		const senha = texto(dados, 'senha');
		if (!senha) return fail(400, { erros: { senha: 'Informe sua senha para confirmar.' } });

		const resultado = await excluirConta(event, senha);
		if (!resultado.ok) {
			const { code, message } = resultado.erro;
			if (code === 'SENHA_INCORRETA') {
				return fail(resultado.status, { erros: { senha: message } });
			}
			return fail(resultado.status, { erro: message });
		}

		limparTokens(event.cookies);
		redirect(303, '/login');
	},

	// RF-05: pede um link novo de confirmação de e-mail
	reenviar: async (event) => {
		const resultado = await reenviarVerificacao(event);
		if (!resultado.ok) return fail(resultado.status, { erroReenvio: resultado.erro.message });
		if (!resultado.dados.enviado) {
			return fail(503, {
				erroReenvio: 'Não foi possível enviar agora. Tente de novo em instantes.'
			});
		}
		return { reenviado: true };
	}
};
