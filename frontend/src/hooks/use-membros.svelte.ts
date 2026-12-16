import { escolasApi } from '#lib/api/escolas.ts';
import type { Membro } from '#tipos/index.ts';
import { useAcao } from './use-acao.svelte.ts';

/** Lista de membros da escola com desativar e reativar (UC-08, RF-16). */
export function useMembros(inicial: () => Membro[]) {
	let membros = $state<Membro[]>(inicial());
	const acao = useAcao();

	async function alterar(usuarioId: string, ativar: boolean): Promise<boolean> {
		const desfecho = await acao.executar(
			usuarioId,
			() => (ativar ? escolasApi.reativarMembro(usuarioId) : escolasApi.desativarMembro(usuarioId)),
			{ sucesso: ativar ? 'Membro reativado.' : 'Membro desativado.' }
		);
		if (desfecho.ok) {
			const atualizado = desfecho.valor;
			membros = membros.map((m) => (m.usuario_id === atualizado.usuario_id ? atualizado : m));
		}
		return desfecho.ok;
	}

	return {
		get membros() {
			return membros;
		},
		get ocupado() {
			return acao.ocupado;
		},
		desativar: (id: string) => alterar(id, false),
		reativar: (id: string) => alterar(id, true)
	};
}
