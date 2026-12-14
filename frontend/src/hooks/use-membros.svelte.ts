import { escolasApi } from '#lib/api/escolas.ts';
import { mensagemDoErro } from '#lib/formatadores.ts';
import { storeToast } from '#store/store-toast.svelte.ts';
import type { Membro } from '#tipos/index.ts';

/** Lista de membros da escola com desativar e reativar (UC-08, RF-16). */
export function useMembros(inicial: () => Membro[]) {
	let membros = $state<Membro[]>(inicial());
	let ocupado = $state<string | null>(null);

	function substituir(atualizado: Membro) {
		membros = membros.map((m) => (m.usuario_id === atualizado.usuario_id ? atualizado : m));
	}

	async function alterar(usuarioId: string, ativar: boolean): Promise<boolean> {
		ocupado = usuarioId;
		try {
			const atualizado = ativar
				? await escolasApi.reativarMembro(usuarioId)
				: await escolasApi.desativarMembro(usuarioId);
			substituir(atualizado);
			storeToast.sucesso(ativar ? 'Membro reativado.' : 'Membro desativado.');
			return true;
		} catch (e) {
			storeToast.erro(mensagemDoErro(e));
			return false;
		} finally {
			ocupado = null;
		}
	}

	return {
		get membros() {
			return membros;
		},
		get ocupado() {
			return ocupado;
		},
		desativar: (id: string) => alterar(id, false),
		reativar: (id: string) => alterar(id, true)
	};
}
