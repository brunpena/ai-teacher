import { fail, redirect } from '@sveltejs/kit';
import { inicioDaSessao } from '#lib/navegacao.ts';
import { entrarPorCodigo } from '#lib/server/auth.ts';
import type { Actions, PageServerLoad } from './$types';

/** Mínimo de caracteres da senha, só como dica na tela: quem valida é o backend (RNF-04). */
const SENHA_MINIMA_DICA = 8;

function texto(dados: FormData, nome: string): string {
	const valor = dados.get(nome);
	return typeof valor === 'string' ? valor : '';
}

// UC-24 / RF-44: página pública. Quem já está logado vai para a própria área
// (e entra na disciplina pelo botão de Minhas disciplinas).
export const load: PageServerLoad = ({ locals, url }) => {
	if (locals.sessao) redirect(303, inicioDaSessao(locals.sessao));
	return {
		escolaSlug: locals.escolaSlug,
		modo: url.searchParams.get('modo') === 'nova' ? ('nova' as const) : ('conta' as const),
		senhaMinima: SENHA_MINIMA_DICA
	};
};

export const actions: Actions = {
	default: async (event) => {
		const dados = await event.request.formData();
		const modo = texto(dados, 'modo') === 'nova' ? 'nova' : 'conta';
		const codigo = texto(dados, 'codigo').trim();
		const senhaDisciplina = texto(dados, 'senha_disciplina');
		const email = texto(dados, 'email').trim();
		const senha = texto(dados, 'senha');
		const nome = texto(dados, 'nome').trim();
		const valores = { codigo, email, nome };

		if (!codigo || !senhaDisciplina) {
			return fail(400, {
				modo,
				valores,
				erro: 'Informe o código e a senha da disciplina.'
			});
		}
		if (!email || !senha || (modo === 'nova' && !nome)) {
			return fail(400, { modo, valores, erro: 'Preencha todos os campos.' });
		}

		const resultado = await entrarPorCodigo(event, {
			codigo,
			senhaDisciplina,
			email,
			senha,
			aceiteTermos: dados.get('termos') !== null,
			nome: modo === 'nova' ? nome : undefined
		});

		if (!resultado.ok) {
			const { code, message } = resultado.erro;
			switch (code) {
				case 'TERMOS_NAO_ACEITOS':
					return fail(resultado.status, { modo, valores, erros: { termos: message } });
				case 'SENHA_CURTA':
				case 'CREDENCIAIS_INVALIDAS':
					return fail(resultado.status, { modo, valores, erros: { senha: message } });
				default:
					// Código ou senha da disciplina errados, entradas fechadas, limite de tentativas...
					return fail(resultado.status, { modo, valores, erro: message });
			}
		}

		redirect(303, `/minhas-disciplinas/${resultado.tokens.disciplina_id}`);
	}
};
