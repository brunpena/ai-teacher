/** Espelha os schemas de backend/app/modules/escolas/schemas.py. */

import type { EscolaResumo } from './auth.ts';

/** `EscolaOut`: escola completa (o superadmin lê; o admin só vê a própria escola pelo subdomínio). */
export interface Escola extends EscolaResumo {
	ativa: boolean;
	criado_em: string;
}

/** `EscolaNaLista`: linha do painel do superadmin, com o status do primeiro admin. */
export interface EscolaNaLista extends Escola {
	admins: number;
	convites_admin_pendentes: number;
}

/** `EscolaCadastrar` (UC-06, RF-10): nome, subdomínio e e-mail de quem vai administrar. */
export interface EscolaCadastrar {
	nome: string;
	slug: string;
	email_admin: string;
}

/** `ConviteOut`: sem o token, que só existe no e-mail enviado. */
export interface Convite {
	id: string;
	email: string;
	papel: string;
	expira_em: string;
}

/** `EscolaCadastrada` (UC-06). `convite_enviado` falso: a escola foi criada e o convite pode ser reenviado. */
export interface EscolaCadastrada {
	escola: Escola;
	convite: Convite;
	convite_enviado: boolean;
}

/** Papel que o admin pode convidar (RF-11). O admin da escola é convidado pelo superadmin (RF-10). */
export type PapelConvidado = 'professor' | 'aluno';

export type StatusConvite = 'pendente' | 'aceito' | 'expirado';

/** Motivo pelo qual um e-mail da lista colada foi recusado. */
export type MotivoRecusa = 'email_invalido' | 'ja_e_membro' | 'convite_pendente';

/** `ConviteEnviado`: convite criado; `enviado` falso quer dizer que a fila de e-mail falhou. */
export interface ConviteEnviado extends Convite {
	enviado: boolean;
}

/** `ConviteNaLista` (UC-08, RF-12). */
export interface ConviteNaLista extends Convite {
	status: StatusConvite;
	criado_em: string;
	aceito_em: string | null;
}

/** `ConvidarMembros` (UC-08, RF-11). Cada item pode ser uma lista colada inteira. */
export interface ConvidarMembros {
	emails: string[];
	papel: PapelConvidado;
}

/** `EmailRecusado`. */
export interface EmailRecusado {
	email: string;
	motivo: MotivoRecusa;
}

/** `ConvitesCriados`. */
export interface ConvitesCriados {
	convidados: ConviteEnviado[];
	recusados: EmailRecusado[];
}

export type PapelMembro = 'admin' | 'professor' | 'aluno';

/** `ResumoEscola`: contagens da visão geral do admin, sem dados pessoais. */
export interface ResumoEscola {
	membros_ativos: number;
	professores: number;
	alunos: number;
	convites_pendentes: number;
	disciplinas_ativas: number;
}

/** `MembroOut` (UC-08, RF-16). */
export interface Membro {
	usuario_id: string;
	nome: string;
	email: string;
	papel: PapelMembro;
	ativo: boolean;
	criado_em: string;
}
