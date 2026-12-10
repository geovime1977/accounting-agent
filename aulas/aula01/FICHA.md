# Ficha de estudo — Aula 1 · O que é um agente inteligente

**Data:** 25/11/2026 · **Instrutor:** Celso Azevedo (I2A2) · **Ciclo 1:** Fundamentos de agentes

## Em uma frase
Um agente é um LLM que **dirige o próprio processo e escolhe as ferramentas**; o curso existe para atravessar a distância entre o protótipo que funciona na demo e o sistema que roda em produção.

## Visão geral

**Qual solução usar?**

```mermaid
flowchart TD
    A["Tenho uma tarefa com IA"] --> B{"Basta uma resposta em texto?"}
    B -- sim --> C["LLM ou chatbot"]
    B -- não --> D{"Os passos são sempre os mesmos?"}
    D -- sim --> E["Workflow<br/>caminho fixo no código"]
    D -- não --> F{"Risco alto ou auditoria?"}
    F -- sim --> G["Workflow + aprovação humana"]
    F -- não --> H["Agente<br/>o LLM decide o próximo passo"]
```

**O projeto integrador: AccountingAgent**

```mermaid
flowchart LR
    R["1 Recebe<br/>documento fiscal"] --> I["2 Interpreta<br/>natureza da operação"]
    I --> P["3 Propõe<br/>lançamento + justificativa"]
    P --> V["4 Valida<br/>confere e dá confiança"]
    V --> A["5 Aprova<br/>humano decide e fica registrado"]
    A --> O["6 Opera<br/>API em contêiner"]
```

**Os três experimentos e o que cada um ensinou**

```mermaid
flowchart LR
    E1["Repetir a pergunta 3x"] -->|"redação muda"| L1["Saída estruturada"]
    E2["Pedir saldo do banco"] -->|"modelo não tem o dado"| L2["Ferramentas"]
    E3["Dar o plano de contas"] -->|"resposta melhora"| L3["Contexto"]
    L1 & L2 & L3 --> A2["Aula 2: agent loop"]
```

## Conceitos centrais

| Termo | O que é | Quando usar |
|---|---|---|
| LLM | gera texto a partir de um prompt | basta uma resposta em texto |
| Chatbot | conversa e guarda o histórico | diálogo com o usuário |
| Workflow | LLM + ferramentas em caminhos de código predefinidos | os passos são sempre os mesmos; risco alto ou auditoria |
| Agente | o LLM decide o próximo passo e a ferramenta | os passos dependem do que se encontra no caminho |

- **Projeto integrador — AccountingAgent:** recebe documento fiscal → interpreta → propõe lançamento com evidência → valida e informa confiança → pede aprovação humana e registra para auditoria → opera por API em contêiner.
- **Primeira chamada (LangChain):** `prompt | llm` forma uma *chain*. A chave vem do segredo `OPENAI_API_KEY`, nunca do código.

## Como o curso funciona
- 24 encontros, 6 ciclos de 4 aulas, 1 desafio por ciclo (código + relatório + evidências + repositório GitHub), prazo até a véspera do ciclo seguinte.
- **Um repositório só (monorepo)**: o agente evolui ao longo do curso. Python obrigatório; FastAPI permitido.
- Duplas no máximo. Presença por questionário após a aula; faltar à 1ª aula elimina; mínimo de 75%.
- Avaliação por competência (1 a 5 estrelas): agent loop, ferramentas, contexto, memória, RAG, multiagente, harness, segurança, observabilidade, avaliação, produção.

## O que eu fiz
- Estrutura do projeto (`src/accounting_agent/{llm,agents,tools,skills}`, `tests/`, `docs/`), `uv`, `.env` fora do git, licença MIT.
- `scripts/primeira_chamada.py` e três experimentos (`docs/experimentos.md`):

| Experimento | Resultado | Lição |
|---|---|---|
| Repetir a pergunta 3 vezes | mesmo sentido, redação diferente na 3ª | texto livre quebra quem compara texto → **saída estruturada** |
| Pedir dado externo (saldo do banco) | o modelo não inventou e pediu o extrato | o dado só chega por **ferramenta** |
| Dar contexto (plano de contas no prompt) | passou a responder com o código da conta | **contexto** muda a qualidade da resposta |

## Armadilhas
- Achar que "chamar a API" é o difícil: o difícil é confiabilidade, segurança e avaliação.
- Usar agente onde um workflow resolve: mais autonomia = mais risco e custo.

## Perguntas de revisão
1. Qual a diferença prática entre workflow e agente? Dê um exemplo contábil de cada.
2. Por que o experimento 1 justifica saída estruturada?
3. O que o experimento 2 diz sobre alucinação e ferramentas?
4. Quais são as 6 etapas do AccountingAgent no projeto integrador?

## Ponte para a Aula 2
Os três problemas dos experimentos (variação, falta de dado, falta de contexto) são resolvidos na Aula 2 com engenharia de prompt, saída estruturada e o agent loop com ferramentas.
