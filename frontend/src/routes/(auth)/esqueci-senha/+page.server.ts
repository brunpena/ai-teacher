import { fail } from '@sveltejs/kit';
import { esqueciSenha } from '#lib/server/auth.ts';
import type { Actions, PageServerLoad } from './$types';

function texto(dados: FormData, nome: string): string {
	const valor = dados.get(nome);
	return typeof valor === 'string' ? valor : '';
}

export const load: PageServerLoad = (event) => {
	event.setHeaders({ 'cache-control': 'no-store', 'x-robots-tag': 'noindex' });
	return {};
};

export const actions: Actions = {
	// UC-03 / RF-04: a API responde igual exista a conta ou não; o front mostra a mensagem dela
	default: async (event) => {
		const dados = await event.request.formData();
		const email = texto(dados, 'email').trim();
		if (!email) return fail(400, { email, erro: 'Informe o seu e-mail.' });

		const resultado = await esqueciSenha(event, email);
		if (!resultado.ok) return fail(resultado.status, { email, erro: resultado.erro.message });
		return { email: '', mensagem: resultado.dados.mensagem };
	}
};
