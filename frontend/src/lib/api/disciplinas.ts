import { api } from '#lib/api-client.ts';
import type {
	Acesso,
	AcessoAtualizar,
	AlunoDisciplina,
	AtribuirProfessor,
	Disciplina,
	DisciplinaAtualizar,
	DisciplinaCriada,
	DisciplinaCriar,
	DisciplinaDetalhe,
	EntrarComCodigo,
	Professor,
	SenhaAcesso,
	SenhaAcessoTrocar,
	Tutor,
	TutorConfigurar
} from '#tipos/index.ts';

/** Conector de `/disciplinas`: disciplinas, professores, acesso, alunos e tutor (UC-09, UC-10, UC-12, UC-17). */
export const disciplinasApi = {
	/** GET /disciplinas?arquivada= (admin: todas; professor: as suas; aluno: as matriculadas) */
	listar: (arquivada?: boolean) => api.get<Disciplina[]>('/disciplinas', { arquivada }),

	/** POST /disciplinas (UC-09). A senha de acesso volta só nesta resposta. */
	criar: (dados: DisciplinaCriar) => api.post<DisciplinaCriada>('/disciplinas', dados),

	/** POST /disciplinas/entrar: aluno logado entra com código e senha (UC-24). */
	entrar: (dados: EntrarComCodigo) => api.post<Disciplina>('/disciplinas/entrar', dados),

	/** GET /disciplinas/{id} */
	obter: (id: string) => api.get<DisciplinaDetalhe>(`/disciplinas/${id}`),

	/** PATCH /disciplinas/{id}: só os campos enviados mudam */
	atualizar: (id: string, dados: DisciplinaAtualizar) =>
		api.patch<DisciplinaDetalhe>(`/disciplinas/${id}`, dados),

	/** POST /disciplinas/{id}/arquivar */
	arquivar: (id: string) => api.post<DisciplinaDetalhe>(`/disciplinas/${id}/arquivar`),

	/** POST /disciplinas/{id}/desarquivar */
	desarquivar: (id: string) => api.post<DisciplinaDetalhe>(`/disciplinas/${id}/desarquivar`),

	/** POST /disciplinas/{id}/professores (RF-14). Devolve a lista atualizada. */
	atribuirProfessor: (id: string, dados: AtribuirProfessor) =>
		api.post<Professor[]>(`/disciplinas/${id}/professores`, dados),

	/** DELETE /disciplinas/{id}/professores/{usuarioId}. Devolve a lista atualizada. */
	removerProfessor: (id: string, usuarioId: string) =>
		api.delete<Professor[]>(`/disciplinas/${id}/professores/${usuarioId}`),

	/** GET /disciplinas/{id}/acesso (RF-15) */
	verAcesso: (id: string) => api.get<Acesso>(`/disciplinas/${id}/acesso`),

	/** PATCH /disciplinas/{id}/acesso: troca o código ou abre/fecha as entradas (UC-10) */
	atualizarAcesso: (id: string, dados: AcessoAtualizar) =>
		api.patch<Acesso>(`/disciplinas/${id}/acesso`, dados),

	/** POST /disciplinas/{id}/acesso/senha: sem `senha` no corpo, o sistema gera uma (RF-45) */
	trocarSenhaAcesso: (id: string, dados: SenhaAcessoTrocar = {}) =>
		api.post<SenhaAcesso>(`/disciplinas/${id}/acesso/senha`, dados),

	/** GET /disciplinas/{id}/alunos?ativa= (RF-45) */
	listarAlunos: (id: string, ativa?: boolean) =>
		api.get<AlunoDisciplina[]>(`/disciplinas/${id}/alunos`, { ativa }),

	/** POST /disciplinas/{id}/alunos/{usuarioId}/remover */
	removerAluno: (id: string, usuarioId: string) =>
		api.post<AlunoDisciplina>(`/disciplinas/${id}/alunos/${usuarioId}/remover`),

	/** POST /disciplinas/{id}/alunos/{usuarioId}/readmitir */
	readmitirAluno: (id: string, usuarioId: string) =>
		api.post<AlunoDisciplina>(`/disciplinas/${id}/alunos/${usuarioId}/readmitir`),

	/** GET /disciplinas/{id}/tutor (UC-12) */
	verTutor: (id: string) => api.get<Tutor>(`/disciplinas/${id}/tutor`),

	/** PUT /disciplinas/{id}/tutor (UC-12, RF-19, RF-20) */
	configurarTutor: (id: string, dados: TutorConfigurar) =>
		api.put<Tutor>(`/disciplinas/${id}/tutor`, dados)
};
