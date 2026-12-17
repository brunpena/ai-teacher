import { escolasApi } from '#lib/api/escolas.ts';
import { executar } from '#lib/executar.ts';
import type { Membro } from '#tipos/index.ts';

/** Lista de membros da escola com desativar e reativar (UC-08, RF-16). */
class Membros {
	membros = $state<Membro[]>([]);
	/** Id do membro com ação em andamento. */
	ocupado = $state<string | null>(null);

	constructor(inicial: Membro[]) {
		this.membros = inicial;
	}

	private async alterar(usuarioId: string, ativar: boolean): Promise<boolean> {
		this.ocupado = usuarioId;
		const ok = await executar(
			async () => {
				const novo = ativar
					? await escolasApi.reativarMembro(usuarioId)
					: await escolasApi.desativarMembro(usuarioId);
				this.membros = this.membros.map((m) => (m.usuario_id === novo.usuario_id ? novo : m));
			},
			{ sucesso: ativar ? 'Membro reativado.' : 'Membro desativado.' }
		);
		this.ocupado = null;
		return ok;
	}

	desativar = (id: string) => this.alterar(id, false);
	reativar = (id: string) => this.alterar(id, true);
}

export const useMembros = (inicial: () => Membro[]) => new Membros(inicial());
