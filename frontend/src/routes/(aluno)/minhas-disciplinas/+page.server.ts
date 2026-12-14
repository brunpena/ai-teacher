import { fail } from '@sveltejs/kit';
import { entrarNaDisciplina, listarMinhasDisciplinas } from '#lib/server/disciplinas.ts';
import type { Actions, PageServerLoad } from './$types';

function texto(dados: FormData, nome: string): string {
	const valor = dados.get(nome);
	return typeof valor === 'string' ? valor : '';
}

// UC-17 / RF-28: as disciplinas em que o aluno está matriculado.
export const load: PageServerLoad = async (event) => {
	const resultado = await listarMinhasDisciplinas(event);
	return resultado.ok
		? { disciplinas: resultado.disciplinas, erro: null }
		: { disciplinas: [], erro: resultado.erro };
};

export const actions: Actions = {
	// UC-24: aluno já logado entra com código e senha; a lista recarrega sozinha
	entrar: async (event) => {
		const dados = await event.request.formData();
		const codigo = texto(dados, 'codigo').trim();
		const senha = texto(dados, 'senha');
		if (!codigo || !senha) {
			return fail(400, { entrar: { codigo, erro: 'Informe o código e a senha da disciplina.' } });
		}

		const resultado = await entrarNaDisciplina(event, codigo, senha);
		if (!resultado.ok) {
			return fail(resultado.status, { entrar: { codigo, erro: resultado.erro.message } });
		}
		return { nome: resultado.disciplina.nome };
	}
};
