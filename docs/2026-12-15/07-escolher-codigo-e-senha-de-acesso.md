# Professor escolhe o código e a senha de acesso

**Mensagem do commit:** `feat: professor escolhe o código e a senha de acesso da disciplina`

## O que mudou
- `AcessoOut` devolve `senha_minimo` (do `SENHA_DISCIPLINA_CARACTERES` do arquivo de limites), para o front avisar antes de enviar (RF-15, RNF-16).
- Novo `ModalEditarAcesso`: o professor ou o admin digita o código ou a senha; a validação final continua no backend (formato, unicidade e mínimo).
- `useAcessoDisciplina` ganha `definirSenha` e `alterarCodigo`; o cartão de acesso mostra as ações "Alterar código" e "Definir minha senha" ao lado de "Gerar senha" (UC-10).
- Teste de acesso em `test_disciplinas.py` confere o campo novo.

## Por quê
O professor queria um código e uma senha fáceis de passar em sala, em vez de só aceitar os gerados pelo sistema.

## Arquivos principais
- `backend/app/modules/disciplinas/schemas.py`
- `backend/app/modules/disciplinas/service.py`
- `frontend/src/componentes/disciplinas/modal-editar-acesso.svelte`
- `frontend/src/componentes/disciplinas/cartao-acesso.svelte`
- `frontend/src/hooks/use-acesso-disciplina.svelte.ts`
