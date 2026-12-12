import { fail, redirect } from '@sveltejs/kit';
import { destinoSeguro, inicioDaSessao } from '#lib/navegacao.ts';
import { entrar } from '#lib/server/auth.ts';
import type { Actions, PageServerLoad } from './$types';

/** Valor de texto de um campo do formulário ('' se faltar ou vier como arquivo). */
function texto(dados: FormData, nome: string): string {
	const valor = dados.get(nome);
	return typeof valor === 'string' ? valor : '';
}

// Quem já está logado não vê o login: vai para o destino pedido ou para a própria área.
export const load: PageServerLoad = ({ locals, url }) => {
	const voltar = destinoSeguro(url.searchParams.get('voltar'));
	if (locals.sessao) redirect(303, voltar ?? inicioDaSessao(locals.sessao));
	return { escolaSlug: locals.escolaSlug, voltar };
};

export const actions: Actions = {
	// UC-02: a API confere e-mail, senha e vínculo com a escola do subdomínio
	default: async (event) => {
		const dados = await event.request.formData();
		const email = texto(dados, 'email').trim();
		const senha = texto(dados, 'senha');
		const voltar = destinoSeguro(texto(dados, 'voltar') || null);

		if (!email || !senha) return fail(400, { email, erro: 'Informe o e-mail e a senha.' });

		const resultado = await entrar(event, email, senha);
		if (!resultado.ok) return fail(resultado.status, { email, erro: resultado.erro.message });

		const { sessao } = resultado.tokens;
		redirect(
			303,
			voltar ??
				inicioDaSessao({
					usuarioId: sessao.usuario.id,
					papel: sessao.papel,
					isSuperadmin: sessao.is_superadmin
				})
		);
	}
};
