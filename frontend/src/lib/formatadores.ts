/** Data curta no padrão brasileiro (ex.: 14/12/2026). */
export function formatarData(iso: string): string {
	return new Date(iso).toLocaleDateString('pt-BR');
}

/** Mensagem de um erro capturado de uma chamada à API. */
export function mensagemDoErro(e: unknown): string {
	return e instanceof Error && e.message ? e.message : 'Algo deu errado. Tente de novo.';
}

export const ROTULO_PAPEL: Record<string, string> = {
	admin: 'Administrador',
	professor: 'Professor',
	aluno: 'Aluno'
};

export const ROTULO_STATUS_CONVITE: Record<string, string> = {
	pendente: 'Pendente',
	aceito: 'Aceito',
	expirado: 'Expirado'
};
