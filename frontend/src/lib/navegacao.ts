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
