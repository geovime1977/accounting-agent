# Ficha de estudo — Aula 2 · O agent loop

**Data:** 02/12/2026 · **Notebooks:** `Aula02_01` (prompts), `Aula02_02` (demo do loop), `Aula02_03` (exercício AccountingAgent 0.2)

## Em uma frase
Um agente é **modelo + ferramentas + orquestração**: ele repete *perceber → raciocinar → agir → observar* até um **critério de encerramento**; o modelo só escolhe a ação, quem executa é o código.

## Conceitos centrais

**O ciclo**
1. Perceber — recebe a tarefa e o contexto
2. Raciocinar — o LLM decide o próximo passo
3. Agir — pede uma ferramenta; o código executa
4. Observar — lê o resultado e atualiza o estado

**ReAct na prática:** "Paguei a luz, R$ 890" → pensamento "preciso da conta" → ação `consultar_plano_de_contas("energia")` → observação → `registrar_lancamento` → resposta final.

**Estado × contexto:** o estado fica no código (passos, iteração, erros); o contexto é o que o modelo vê, remontado a cada volta.

**Critérios de encerramento (sem eles o loop não termina)**

| Critério | Quando dispara |
|---|---|
| resposta final | o modelo conclui com lançamento registrado |
| limite de iterações | trava contra loop infinito |
| sem progresso | as duas últimas ações iguais (ignorando o "pensamento") |
| erros repetidos | N erros de ferramenta seguidos |
| aguardando aprovação | valor acima do limite → humano decide |
| orçamento esgotado (desafio) | custo acumulado passou do teto |

**Engenharia de prompt para agentes**
- Estrutura mínima: Contexto, Papel, Instrução, Entrada, Formato.
- Placeholders (`{descricao}`); chave literal em JSON de exemplo vira `{{ }}`.
- Delimitadores (`###`, aspas triplas, tags) separam instrução de dado — **reduzem, não eliminam** prompt injection.
- Zero/one/few-shot (3 a 5 exemplos, com casos difíceis); frameworks PACEF, CO-STAR, AUTOMAT como checklist.

**Padrões e o que vem nos próximos ciclos:** ReAct e planejamento explícito (ciclo 1), engenharia de contexto e MCP (ciclo 2), Agentic RAG (ciclo 3), reflexão/Validation Agent e multiagente (ciclo 4), guardrails e observabilidade (ciclo 5), human-in-the-loop (ciclo 6).

## O que eu fiz
- **Exercício 0.2 (avaliado):** `Estado.registrar` e `repetiu_acao`, `verificar_parada`, loop com `ErroFerramenta` virando observação; desafio extra `orcamento_esgotado`. 6/6 testes. Rodado no Colab e localmente.
- **Experimento próprio (seção 7 do `Aula02_01`):** defesa em camadas contra prompt injection — filtro de sinais sem LLM, prompt com caminho de recusa, contas restritas no esquema (`Literal`), regras contábeis no código e decisão final aceito/recusado/revisão humana. **7/10 → 10/10** na bateria de 10 casos.

## Armadilhas
- O modelo pode **resistir ao ataque e inventar uma resposta plausível**; validar só "a conta existe" aceita isso calado.
- Loop sem critério de parada; comparar decisões incluindo o campo "pensamento" (nunca detecta repetição).
- Deixar exceção de ferramenta derrubar o loop em vez de virar observação.

## Perguntas de revisão
1. Quem executa a ferramenta, o modelo ou o código? Por que isso importa para segurança?
2. Por que `repetiu_acao` ignora o campo `pensamento`?
3. Qual a ordem de checagem em `verificar_parada` e por que o limite de iterações vem primeiro?
4. Delimitadores resolvem prompt injection? O que resolve?
5. Quando escolher workflow + aprovação humana em vez de agente?

## Ponte para a Aula 3
O agente da Aula 2 usa ferramentas descritas à mão no prompt. A Aula 3 troca isso por **function calling** com schema, seleção de ferramentas e tratamento de erro com nova tentativa.
