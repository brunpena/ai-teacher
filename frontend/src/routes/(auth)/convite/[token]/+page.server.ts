import { fail, redirect } from '@sveltejs/kit';
import { inicioDaSessao } from '#lib/navegacao.ts';
import { aceitarConvite, consultarConvite } from '#lib/server/auth.ts';
import type { Actions, PageServerLoad } from './$types';

/** Mínimo de caracteres da senha, só como dica na tela: quem valida é o backend (RNF-04). */
const SENHA_MINIMA_DICA = 8;

function texto(dados: FormData, nome: string): string {
	const valor = dados.get(nome);
	return typeof valor === 'string' ? valor : '';
}

/** Mensagem da tela para cada motivo de o convite não poder ser usado. */
function mensagemIndisponivel(code: string, status: number): { titulo: string; descricao: string } {
	switch (code) {
		case 'CONVITE_EXPIRADO':
			return { titulo: 'Este convite venceu', descricao: 'O prazo para aceitar o convite acabou.' };
		case 'CONVITE_JA_ACEITO':
			return {
				titulo: 'Este convite já foi usado',
				descricao: 'Esta conta já foi criada a partir deste link.'
			};
		case 'ESCOLA_SUSPENSA':
			return {
				titulo: 'Escola indisponível',
				descricao: 'O acesso desta escola está suspenso no momento.'
			};
		case 'SEM_CONEXAO':
		case 'ERRO':
			return {
				titulo: 'Não foi possível abrir o convite',
				descricao: 'Tivemos um problema para falar com o servidor. Tente de novo em instantes.'
			};
		default:
			return status === 404 || code === 'CONVITE_INVALIDO'
				? {
						titulo: 'Convite não encontrado',
						descricao: 'O link está incorreto ou o convite foi cancelado.'
					}
				: {
						titulo: 'Não foi possível abrir o convite',
						descricao: 'Confira o link recebido ou tente de novo em instantes.'
					};
	}
}

// UC-01: consulta o convite no servidor. O token nunca vai para a URL da API (vai no corpo).
export const load: PageServerLoad = async (event) => {
	// O link do convite não deve ficar em cache nem ser indexado
	event.setHeaders({ 'cache-control': 'no-store', 'x-robots-tag': 'noindex' });

	const resultado = await consultarConvite(event, event.params.token);
	if (!resultado.ok) {
		return {
			convite: null,
			indisponivel: mensagemIndisponivel(resultado.erro.code, resultado.status),
			senhaMinima: SENHA_MINIMA_DICA
		};
	}
	return { convite: resultado.convite, indisponivel: null, senhaMinima: SENHA_MINIMA_DICA };
};

export const actions: Actions = {
	// UC-01 / RF-01: aceita o convite, grava a sessão como no login e vai para a área do papel
	default: async (event) => {
		const dados = await event.request.formData();
		const nome = texto(dados, 'nome').trim();
		const senha = texto(dados, 'senha');
		const aceiteTermos = dados.get('termos') !== null;

		// Sem senha não há o que enviar; o resto é validado pelo backend
		if (!senha) return fail(400, { nome, erros: { senha: 'Informe a senha.' } });

		const resultado = await aceitarConvite(event, {
			token: event.params.token,
			nome: nome || undefined,
			senha,
			aceiteTermos
		});

		if (!resultado.ok) {
			const { code, message } = resultado.erro;
			switch (code) {
				case 'NOME_OBRIGATORIO':
					return fail(resultado.status, { nome, erros: { nome: message } });
				case 'SENHA_CURTA':
				case 'CREDENCIAIS_INVALIDAS':
					return fail(resultado.status, { nome, erros: { senha: message } });
				case 'TERMOS_NAO_ACEITOS':
					return fail(resultado.status, { nome, erros: { termos: message } });
				default:
					// Convite vencido ou usado no meio do preenchimento, conta bloqueada, etc.
					return fail(resultado.status, { nome, erro: message });
			}
		}

		const { sessao } = resultado.tokens;
		redirect(
			303,
			inicioDaSessao({
				usuarioId: sessao.usuario.id,
				papel: sessao.papel,
				isSuperadmin: sessao.is_superadmin
			})
		);
	}
};
