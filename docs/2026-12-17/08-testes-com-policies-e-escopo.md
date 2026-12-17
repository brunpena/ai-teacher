# Testes alinhados às policies por papel e à checagem de escopo

**Mensagem do commit:** `test(back): troca de senha e jornada seguem as policies e a checagem de escopo`

## O que mudou
- `test_disciplinas.py`: professor de outra disciplina que tenta trocar a senha recebe 404, não 403. O `SELECT ... FOR UPDATE` passa pela policy de UPDATE da migration 0006, e a linha não aparece para ele (a troca continua bloqueada, RN-02).
- `test_jornada.py`: a IA falsa responde "permitir" à checagem de escopo (UC-18). Antes, a checagem consumia a classificação da fila e a pergunta de continuação não era reescrita (RF-42).

## Por quê
Os dois testes falhavam desde os commits das policies por papel e da proteção do tutor. O comportamento do sistema está certo; os testes não tinham acompanhado.

## Arquivos principais
- `backend/tests/test_disciplinas.py`
- `backend/tests/test_jornada.py`
