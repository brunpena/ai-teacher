import type { NomeIcone } from '#componentes/ui/icones.ts';
import type { Papel, Sessao } from '#tipos/sessao.ts';

/** Página inicial de cada papel na escola. */
export const INICIO_POR_PAPEL: Record<Papel, string> = {
	aluno: '/minhas-disciplinas',
	professor: '/disciplinas',
	admin: '/painel'
};

/** Painel global do superadmin (admin.aivo.app), quando ele entra sem escola. */
export const INICIO_SUPERADMIN = '/escolas';

/** Para onde mandar quem acabou de entrar ou abriu uma área que não é a sua (RF-06). */
export function inicioDaSessao(sessao: Sessao | null): string {
	if (sessao?.papel) return INICIO_POR_PAPEL[sessao.papel];
	if (sessao?.isSuperadmin) return INICIO_SUPERADMIN;
	return '/login';
}

/**
 * Destino do `?voltar=` depois do login. Só aceita caminhos do próprio site,
 * para o link de login não virar redirecionamento para outro domínio.
 */
export function destinoSeguro(voltar: string | null): string | null {
	if (!voltar || !voltar.startsWith('/') || voltar.startsWith('//') || voltar.startsWith('/\\')) {
		return null;
	}
	return voltar;
}

/** Item do IconRail. `href` é também o prefixo usado para marcar o item ativo. */
export interface ItemNavegacao {
	rotulo: string;
	href: string;
	icone: NomeIcone;
}

/** O item está ativo quando o caminho é o dele ou fica abaixo dele. */
export function itemAtivo(caminho: string, href: string): boolean {
	return caminho === href || caminho.startsWith(`${href}/`);
}

/** Itens do rail de cada papel (caminhos fixos: as telas de cada área dependem deles). */
export const ITENS_POR_PAPEL: Record<Papel, ItemNavegacao[]> = {
	aluno: [{ rotulo: 'Minhas disciplinas', href: '/minhas-disciplinas', icone: 'disciplina' }],
	professor: [{ rotulo: 'Disciplinas', href: '/disciplinas', icone: 'disciplina' }],
	admin: [
		{ rotulo: 'Painel da escola', href: '/painel', icone: 'painel' },
		{ rotulo: 'Membros', href: '/escola/membros', icone: 'usuarios' },
		{ rotulo: 'Convites', href: '/escola/convites', icone: 'convite' },
		{ rotulo: 'Disciplinas', href: '/escola/disciplinas', icone: 'disciplina' }
	]
};

/** Itens do rail do superadmin (painel global). */
export const ITENS_SUPERADMIN: ItemNavegacao[] = [
	{ rotulo: 'Escolas', href: '/escolas', icone: 'escola' },
	{ rotulo: 'Uso e custo', href: '/uso', icone: 'uso' }
];

/** Conta do usuário: aparece no rodapé do rail para todos os papéis. */
export const ITEM_CONTA: ItemNavegacao = {
	rotulo: 'Minha conta',
	href: '/conta',
	icone: 'usuario'
};
