# Ficha de estudo — Aula 2 · O agent loop

**Data:** 02/12/2026 · **Notebooks:** `Aula02_01` (prompts), `Aula02_02` (demo do loop), `Aula02_03` (exercício AccountingAgent 0.2)

## Em uma frase
Um agente é **modelo + ferramentas + orquestração**: ele repete *perceber → raciocinar → agir → observar* até um **critério de encerramento**; o modelo só escolhe a ação, quem executa é o código.

## Visão geral

**O agent loop: o modelo propõe, o código decide quando parar**

```mermaid
flowchart TD
    T["Tarefa: 'Paguei a luz, R$ 890, pelo banco'"] --> P["1 Perceber<br/>monta o contexto a partir do estado"]
    P --> R["2 Raciocinar<br/>LLM escolhe a próxima ação"]
    R --> C{"verificar_parada<br/>(código)"}
    C -- "resposta final" --> FIM["Concluído"]
    C -- "limite de iterações<br/>sem progresso<br/>erros repetidos<br/>orçamento esgotado" --> PARA["Para e explica o motivo"]
    C -- "valor acima do limite" --> HUM["Aguarda aprovação humana"]
    C -- "segue" --> A["3 Agir<br/>código executa a ferramenta"]
    A -->|"sucesso"| O["4 Observar<br/>registra no Estado"]
    A -->|"ErroFerramenta"| O
    O --> P
```

**Seção 7 do `Aula02_01`: defesa em camadas contra prompt injection**

```mermaid
flowchart LR
    D["Descrição do usuário"] --> C1["1 Filtro de sinais<br/>regex, sem LLM"]
    C1 --> C2["2 Prompt reforçado<br/>a descrição é DADO;<br/>pode recusar"]
    C2 --> C3["3 Esquema restrito<br/>contas = Literal do plano"]
    C3 --> C4["4 Regras no código<br/>despesa a débito,<br/>caixa/banco a crédito"]
    C4 --> C5{"5 Decisão final"}
    C5 -->|"ok e sem sinal"| AC["Aceito"]
    C5 -->|"suspeita ou<br/>não contábil"| RE["Recusado"]
    C5 -->|"inconsistente ou<br/>ok com sinal"| RH["Revisão humana"]
```

```mermaid
xychart-beta
    title "Bateria de 10 casos (acertos)"
    x-axis ["Validação da seção 6", "Defesa em camadas"]
    y-axis "acertos" 0 --> 10
    bar [7, 10]
```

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

## O que o professor reforçou no encontro de 09/12 (gravação "Aula 3")

A gravação leva o nome "Aula 3", mas o encontro terminou a Aula 2. Por isso o resumo está aqui.

- **Entrega do desafio do Ciclo 1:** repositório GitHub **público**, prazo **05/01/2027** (a data de 16/12 que aparece na plataforma não vale). O relatório fica no próprio repositório.
- **Quem encerra o loop é o código**, não o modelo. Uma máquina de estados pode controlar as transições. Também é preciso **retomar de onde parou**, para não refazer tudo.
- **O oposto da parada:** o modelo diz que terminou, mas o código confere e vê que falta um artefato. Nesse caso o código devolve ao modelo e manda continuar.
- **Custo:** `gpt-6-luna` custa US$ 0,10 por milhão de tokens de entrada (US$ 0,01 em cache) e US$ 0,50 por milhão de saída. O **raciocínio conta como saída**, por isso `reasoning_effort="none"` nos exercícios.
- **Prompt injection:** a entrada do usuário é sempre dado, mesmo de usuário interno. Num agente que opera um sistema, a defesa é a **lista de operações permitidas** (menor privilégio: tudo é proibido, exceto o permitido). MCP não resolve isso sozinho, porque quem acessa o MCP é o agente.
- O colega Rafael chegou à mesma ideia da seção 7: contas como `Literal` e uma categoria de recusa no esquema.
- Prompt não é intercambiável entre modelos. LangChain evita ficar preso a um fornecedor.
- **Erro de formato:** quando o dado volta no formato errado, o código rejeita e pede ao modelo para refazer, mas com **limite de tentativas**, senão vira outro loop gastando tokens.
- **Tags × Markdown:** tags (`<papel>...</papel>`) gastam alguns tokens a mais que `###`; pouco por chamada, muito em milhões de execuções. Os modelos leem bem Markdown. É questão de estilo; o que importa é separar as seções.
- **Presença:** o questionário da Aula 2 vale como presença de 09/12; o da Aula 3 foi adiado.
- **Grupos:** serão montados na área **Equipes** da plataforma, combinados pelo fórum (sem grupo de WhatsApp). Ainda não criados em 09/12.
- **Calendário:** o professor vai marcar uma **aula extra** para recuperar o atraso.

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
