# Política de execução

- Um escritor por worktree; nenhum push, merge, deploy ou acesso a produção.
- Baseline, ticket, configuração e código dos gates devem ficar em um local confiável, fora do alcance de escrita do implementador.
- Não confie em prompts como controles de segurança. Execute em sandbox de sistema operacional com privilégio mínimo e restrição de rede.
- O runner nunca considera stdout do agente prova de aceite. Exige gates e veredito independente ligado ao SHA e hash dos resultados.
- Não alterar critérios, testes existentes para ocultar falha ou gates.
- O exemplo local não implementa autenticação de veredito, sandbox, orçamento, scheduler, Jira, locks ou circuit breaker. Cabe ao operador realizar a revisão e o isolamento.
