import { fail } from '@sveltejs/kit';
import { redefinirSenha } from '#lib/server/auth.ts';
import type { Actions, PageServerLoad } from './$types';

/** Mínimo de caracteres só como dica no front; quem valida é o backend (senha_min_caracteres). */
const SENHA_MINIMA_DICA = 8;

function texto(dados: FormData, nome: string): string {
	const valor = dados.get(nome);
	return typeof valor === 'string' ? valor : '';
}

export const load: PageServerLoad = (event) => {
	// O token está na URL: sem cache e fora da indexação
	event.setHeaders({ 'cache-control': 'no-store', 'x-robots-tag': 'noindex' });
	return { senhaMinima: SENHA_MINIMA_DICA };
};

export const actions: Actions = {
	// UC-03: troca a senha pelo token do e-mail (uso único, prazo do arquivo de limites)
	default: async (event) => {
		const dados = await event.request.formData();
		const senha = texto(dados, 'senha');
		const confirmacao = texto(dados, 'confirmacao');

		if (!senha) return fail(400, { erros: { senha: 'Informe a nova senha.' } });
		if (senha !== confirmacao) {
			return fail(400, { erros: { confirmacao: 'As senhas não conferem.' } });
		}

		const resultado = await redefinirSenha(event, event.params.token, senha);
		if (resultado.ok) return { sucesso: true, mensagem: resultado.dados.mensagem };

		const { code, message } = resultado.erro;
		switch (code) {
			case 'TOKEN_INVALIDO':
			case 'TOKEN_JA_USADO':
			case 'TOKEN_EXPIRADO':
				return fail(resultado.status, { tokenErro: message });
			case 'SENHA_CURTA':
				return fail(resultado.status, { erros: { senha: message } });
			default:
				return fail(resultado.status, { erro: message });
		}
	}
};
