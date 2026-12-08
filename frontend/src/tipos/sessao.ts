/** Papel do usuário na escola ativa (backend/app/core/permissions.py). */
export type Papel = 'admin' | 'professor' | 'aluno';

/** O que o front lê do access token para decidir a navegação. */
export interface Sessao {
	usuarioId: string;
	papel: Papel | null;
	isSuperadmin: boolean;
}
