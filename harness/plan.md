# Plano de exemplo

| Ticket | Status |
|---|---|
| DEMO-1 | ready |

## DEMO-1 — Normalizar nomes

### Intent
Remover espaços nas extremidades de um nome e convertê-lo para minúsculas.

### Boundaries
- Modificar somente src/ e testes adicionais em tests/.
- Preservar os testes existentes.
- Não alterar políticas, dependências ou deploy.

### Mechanical checks
- `normalize("  ANA  ")` retorna `"ana"`.
- O teste de regressão passa.
- A árvore Git fica limpa após o commit.

### Acceptance criteria
- Nenhum efeito externo; implementação legível.
- Gate de escopo aprovado.
- Evidência vinculada ao SHA candidato.

### Human decisions
Nenhuma nesta demonstração.
