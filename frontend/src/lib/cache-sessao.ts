import { browser } from '$app/env';

/**
 * Cache de leituras da API no navegador, só enquanto a sessão está aberta.
 *
 * - Fica **só em memória**: nada vai para localStorage, sessionStorage ou disco. Recarregar
 *   a página ou fechar a aba já apaga tudo. A única coisa que sobrevive entre visitas é o
 *   refresh token, no cookie httpOnly (RNF-01), que evita o login a cada visita.
 * - É **de um usuário só**: `vincularUsuario` (chamado pelo AppShell) apaga tudo quando
 *   quem está logado muda, e o formulário de sair chama `limparCache` (UC-05).
 * - **No servidor não guarda nada**: lá o módulo é compartilhado entre todos os usuários,
 *   então `lerComCache` só repassa a busca.
 *
 * Quem altera um dado atualiza o cache com `gravarCache` (ou tira com `invalidarCache`),
 * para a próxima tela já abrir com o valor novo sem outra chamada.
 */

const entradas = new Map<string, unknown>();
const emAndamento = new Map<string, Promise<unknown>>();
let usuarioAtual: string | null = null;
// Muda a cada limpeza: busca iniciada antes dela não grava o resultado
let geracao = 0;

/** Apaga tudo (sair, troca de usuário). */
export function limparCache(): void {
	entradas.clear();
	emAndamento.clear();
	geracao++;
}

/**
 * Liga o cache ao usuário logado; se for outro, o que estava guardado sai. Na abertura do
 * app (`usuarioAtual` nulo) só adota: o que já carregou veio com o cookie deste usuário.
 */
export function vincularUsuario(usuarioId: string | null): void {
	if (usuarioId === usuarioAtual) return;
	if (usuarioAtual !== null) limparCache();
	usuarioAtual = usuarioId;
}

/**
 * Devolve o valor guardado em `chave` ou busca uma vez. Chamadas iguais em paralelo
 * esperam a mesma busca. Falha não fica guardada: a próxima leitura tenta de novo.
 */
export async function lerComCache<T>(chave: string, buscar: () => Promise<T>): Promise<T> {
	if (!browser) return buscar();
	if (entradas.has(chave)) return entradas.get(chave) as T;

	const pendente = emAndamento.get(chave);
	if (pendente) return pendente as Promise<T>;

	const inicio = geracao;
	const promessa = buscar()
		.then((valor) => {
			// Se o cache foi limpo (saída, troca de usuário) ou invalidado no meio, não guarda
			if (inicio === geracao && emAndamento.get(chave) === promessa) entradas.set(chave, valor);
			return valor;
		})
		.finally(() => {
			if (emAndamento.get(chave) === promessa) emAndamento.delete(chave);
		});
	emAndamento.set(chave, promessa);
	return promessa;
}

/** O valor guardado, sem buscar. */
export function lerDoCache<T>(chave: string): T | undefined {
	return browser ? (entradas.get(chave) as T | undefined) : undefined;
}

/** Guarda o valor atual de um dado que a tela acabou de mudar ou receber. */
export function gravarCache<T>(chave: string, valor: T): void {
	if (!browser) return;
	emAndamento.delete(chave);
	entradas.set(chave, valor);
}

/** Tira do cache as chaves que começam com `prefixo` (a próxima leitura busca de novo). */
export function invalidarCache(prefixo: string): void {
	for (const chave of [...entradas.keys(), ...emAndamento.keys()]) {
		if (chave.startsWith(prefixo)) {
			entradas.delete(chave);
			emAndamento.delete(chave);
		}
	}
}

/** Chaves usadas pelas telas, num lugar só para leitura e escrita não divergirem. */
export const chavesCache = {
	acervo: (disciplinaId: string) => `acervo:${disciplinaId}`,
	conversas: (disciplinaId: string, teste: boolean, materialId: string | null) =>
		`conversas:${disciplinaId}:${teste ? 'teste' : 'aluno'}:${materialId ?? '-'}`,
	mensagens: (disciplinaId: string, conversaId: string) => `mensagens:${disciplinaId}:${conversaId}`
};
