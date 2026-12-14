# Disciplinas, código de acesso, alunos e tutor

**Mensagem do commit:** `feat(disciplinas): disciplinas, professores, código de acesso, matrículas e tutor`

## O que mudou
- Admin cria, edita, arquiva e desarquiva disciplinas; ao criar, o sistema gera o código de acesso (ex.: `LP-7K2Q`), a senha e o tutor padrão (UC-09, RF-13, RF-15, RF-19).
- Admin atribui e remove professores, só membros ativos com papel professor (RF-14).
- Listagem por papel: admin vê todas, professor só as suas, aluno só as com matrícula ativa, com `tutor_liberado` e `arquivada` (UC-17, RF-28, RN-03, RN-10, RN-11).
- Admin e professor da disciplina veem e trocam o código, geram ou definem a senha e abrem ou fecham entradas (UC-10, RF-15, RF-45, RN-16).
- Aluno entra com código e senha: logado (`/disciplinas/entrar`), sem conta (`/auth/disciplina/cadastrar`, cria a conta e manda a verificação de e-mail) ou com conta de outra escola (`/auth/disciplina/entrar`). Tentativas erradas limitadas por usuário ou e-mail e IP; entradas fechadas, disciplina arquivada, matrícula removida e outro papel na escola são recusados (UC-24, RF-01, RF-44, RN-14, RN-16).
- Professor e admin listam, removem e readmitem alunos sem apagar o histórico (RF-45, RN-02).
- Professor configura o tutor (nome, instruções, nível de ajuda, não resolver provas); sem material pronto salva e avisa (UC-12, RF-19, RF-20, RN-10).
- `DisciplinaService` expõe `obter_para_ver/gerenciar/professor/aluno/perguntar` e `tutor_liberado` para os módulos materiais, chat e estatisticas.
- Testes: `test_disciplinas`, `test_entrada_codigo` (com o limite de tentativas) e `test_tutor`; rotas novas no `test_isolamento`.

## Por quê
É a fase 3: sem disciplina, professor atribuído, matrícula e tutor configurado não há onde enviar material nem com quem conversar.

## Arquivos principais
- `backend/app/modules/disciplinas/`
- `backend/app/modules/auth/service.py`
- `backend/app/modules/escolas/service.py`
- `backend/tests/test_disciplinas.py`
- `backend/tests/test_entrada_codigo.py`
- `backend/tests/test_tutor.py`
- `docs/arquitetura/backend.md`
