import { chavesCache, lerComCache } from '#lib/cache-sessao.ts';
import type { Material } from '#tipos/materiais.ts';

/**
 * Carga do acervo da disciplina (UC-14, UC-25) para as abas do professor (material do tutor,
 * listas, acompanhamento, provas antigas). As quatro mostram a mesma lista filtrada, então
 * ela vem da API uma vez e as outras abas reaproveitam o cache da sessão. O `useMateriais`
 * grava ali cada mudança (envio, destino, remoção, status do processamento).
 *
 * Load universal: no servidor (primeira abertura) o `fetch` do SvelteKit chama o proxy /api
 * com os cookies e a resposta segue embutida na página, sem uma segunda chamada na hidratação.
 */
export async function carregarAcervo({
	params,
	fetch
}: {
	params: { id: string };
	fetch: typeof globalThis.fetch;
}) {
	const disciplinaId = params.id;
	try {
		const materiais = await lerComCache(chavesCache.acervo(disciplinaId), async () => {
			const resposta = await fetch(`/api/disciplinas/${disciplinaId}/materiais`, {
				headers: { accept: 'application/json' }
			});
			if (!resposta.ok) throw new Error(String(resposta.status));
			return (await resposta.json()) as Material[];
		});
		return { disciplinaId, materiais, falhou: false };
	} catch {
		return { disciplinaId, materiais: [] as Material[], falhou: true };
	}
}
