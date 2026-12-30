# Run ticket (atendido)

1. Leia harness/policies/execution.md; valide pré-requisitos e prontidão do ticket.
2. O operador prepara um run em ambiente dedicado com o runner confiável (ver README).
3. Delegue ao Implementor; mantenha ticket, perfil e gates fora de seu alcance de escrita. Exija commit e handoff externos.
4. O operador executa check no SHA candidato e examina as evidências. Se os gates falharem, solicite correção ou pare.
5. Delegue ao Evaluator somente leitura, fornecendo ticket e evidências. Persista seu veredito por meio do operador.
6. Execute close; só trate done como sucesso se gates, SHA e veredito estiverem coerentes.
7. Solicite proposta do Learner. Nunca modifique políticas sem revisão humana.
