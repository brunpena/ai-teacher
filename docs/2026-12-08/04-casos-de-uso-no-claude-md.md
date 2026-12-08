# Casos de uso e requisitos como base do projeto

**Mensagem do commit:** `docs: adiciona casos de uso e requisitos e vincula ao CLAUDE.md`

## O que mudou
- Adiciona o documento de casos de uso, requisitos funcionais e não funcionais, regras de negócio e limites do MVP.
- CLAUDE.md ganha a seção "Casos de uso e requisitos (obrigatório)": ler o UC/RF/RN antes de implementar, priorizar os obrigatórios, citar os IDs no registro do commit e perguntar antes de sair do escopo.
- Arquivo de limites fica em `backend/app/config/limits.py` (RNF-16), seguindo a pasta `config/` da arquitetura; a árvore do backend.md foi atualizada.

## Por quê
O documento de casos de uso define o que o sistema faz no MVP. Ligá-lo ao CLAUDE.md garante que toda funcionalidade nova siga os fluxos e as regras de negócio combinados.

## Arquivos principais
- `CLAUDE.md`
- `docs/UC e TR/Casos de uso e requisitos obrigatórios.md`
- `docs/arquitetura/backend.md`
