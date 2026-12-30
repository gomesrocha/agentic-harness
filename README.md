# Agentic Harness

Harness Engineering agnóstico de linguagem para Claude Code e Google Antigravity, por **Prof. Fábio Gomes Rocha** ([fabiogomesrocha.com](https://fabiogomesrocha.com)).

Um repositório didático para separar contratos de engenharia da ferramenta de IA, aplicar gates reproduzíveis e vincular evidências ao commit avaliado. Python 3.10+ e Git; sem dependências Python de terceiros.

**Artigo completo:** [Harness Engineering na prática — Claude Code e Google Antigravity](https://fabiogomesrocha.com/2026/12/30/harness-engineering-claude-code-antigravity/).

## Experimente sem tokens, sem serviços externos

```bash
python3 -m unittest discover -s tests -v
python3 demo.py
```

O demo cria um repositório Git temporário, confirma a baseline, simula um candidato com testes, executa os gates e encerra com um **veredito fixture**. Não invoca modelos nem pretende representar uma avaliação independente real.

## Estrutura

- `harness/roles/`: contratos de Orchestrator, Implementor, Evaluator e Learner.
- `harness/workflows/`: fluxo canônico, track e proposta de overnight run.
- `harness/gates/`: preflight, handoff e escopo.
- `harness/runner.py`: protótipo atendido de prepare → check → close.
- `.claude/` e `.agents/`: adaptadores de agentes e skills (configure no projeto-alvo).
- `harness/profiles/`: perfis JSON de exemplo. O YAML é uma representação conceitual.
- `examples/python/`: baseline e regressão executáveis; Java e TypeScript têm perfis ilustrativos.

## Operação atendida com um agente real

Copie somente a configuração e os contratos necessários para o projeto-alvo. Conserve uma versão **confiável e somente leitura** dos gates, runner, perfil e ticket em um diretório separado. O exemplo não cria sandbox nem fornece isolamento automaticamente. Utilize uma worktree dedicada, sem segredos, com permissões mínimas; teste previamente os comandos.

1. Prepare uma branch compatível com o perfil (por padrão, main) e mantenha a árvore limpa.
2. Do checkout confiável, prepare o run:

```bash
python3 harness/runner.py --repo /caminho/projeto \
  --run /caminho/evidencias/DEMO-1 prepare \
  --profile harness/profiles/python.json --ticket harness/plan.md
```

3. Use `/run-ticket DEMO-1` no Claude Code ou Antigravity com os adaptadores instalados. Informe ao agente o projeto e ticket; o Implementor propõe um commit local e handoff. O operador salva a handoff fora do repo. Não autorize push, merge, deploy ou alteração de políticas.
4. Verifique a versão candidata:

```bash
python3 harness/runner.py --repo /caminho/projeto \
  --run /caminho/evidencias/DEMO-1 check \
  --handoff /caminho/handoff.md
```

5. Entregue ao Evaluator independente o ticket congelado, SHA candidato, diff e resultados dos gates. Verifique o hash SHA-256 de gate-results.json e registre a avaliação num arquivo externo. Exemplo:

```json
{
  "decision": "PASS",
  "candidate_sha": "<SHA do candidato testado>",
  "gate_sha256": "<SHA-256 do gate-results.json>",
  "evidence": "Evidências concretas de cada critério de aceitação"
}
```

6. Feche o run:

```bash
python3 harness/runner.py --repo /caminho/projeto \
  --run /caminho/evidencias/DEMO-1 close \
  --verdict /caminho/verdict.json
```

Um PASS não é suficiente se SHA, estado da árvore ou hash dos gates divergirem. O operador mantém a proveniência e autoria do veredito; a autenticação criptográfica não faz parte do demo. Para REVISE, repita check com novo candidato; HUMAN requer revisão. Não altere o ticket original.

## Limites e próximos passos

Este é um **starter kit didático**, não um serviço pronto para produção. Os 10 testes automatizados dos gates e o fluxo simulado foram executados com sucesso localmente. Os adaptadores são templates baseados nas documentações oficiais, ainda não validados em sessões reais de Claude Code e Antigravity. O código não implementa o executor automático de agentes, overnight drain, locking, circuit breaker, quotas, isolamento de processos, autenticação de evidências ou integração Jira. Os contratos descrevem a evolução. Comandos de build/test são código e só devem rodar em projetos e ambientes confiáveis. Os testes existentes no candidato podem ser adulterados; use testes de aceitação externos e imutáveis para produção.

## Documentação

- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Claude Code permissions](https://code.claude.com/docs/en/permissions)
- [Antigravity subagents](https://antigravity.google/docs/subagents/)
- [Antigravity skills](https://antigravity.google/docs/skills/)
- [Antigravity headless](https://antigravity.google/docs/cli/headless/)
- [Atlassian MCP](https://developer.atlassian.com/cloud/rovo-mcp/)
