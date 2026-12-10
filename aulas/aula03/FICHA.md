# Ficha de estudo — Aula 3 · Tools e function calling (prévia)

**Atenção, gravação × conteúdo:** a gravação de 09/12, chamada "Aula 3 - Tools e function calling", foi usada para **terminar a Aula 2** (critérios de parada, notebooks da Aula 2, prompt injection). O conteúdo de tools começa no próximo encontro. O que foi dito na gravação está resumido na [ficha da Aula 2](../aula02/FICHA.md#o-que-o-professor-reforçou-no-encontro-de-0912-gravação-aula-3). Esta ficha segue a programação e os notebooks `Aula03_*`. Revisar depois da aula ao vivo.
**Notebooks:** `Aula03_01` (schemas), `Aula03_02` (seleção de ferramentas), `Aula03_03` (tratamento de erros), `Aula03_04` (exercício AccountingAgent 0.3)

## Em uma frase
Na Aula 2 o agente inventava o próprio formato de ação. Na 3 ele usa **function calling**: o modelo recebe o **schema** de cada ferramenta e devolve `tool_calls` (nome, argumentos e `id`). Quem executa é o código, e todo erro volta ao modelo como observação.

## Visão geral

**Function calling: quem faz o quê**

```mermaid
sequenceDiagram
    participant U as Usuário
    participant C as Código (seu programa)
    participant M as Modelo
    participant F as Ferramenta
    U->>C: "Paguei a luz, R$ 890"
    C->>M: mensagens + schemas (bind_tools)
    M-->>C: tool_calls: consultar_plano_de_contas("energia"), id=t1
    C->>F: executa com os argumentos
    F-->>C: "4.1.05 - Energia elétrica"
    C->>M: ToolMessage(tool_call_id=t1)
    M-->>C: tool_calls: registrar_lancamento(4.1.05, 1.1.01, 890), id=t2
    C->>F: executa
    F-->>C: "lançamento 1 registrado"
    C->>M: ToolMessage(tool_call_id=t2)
    M-->>C: resposta final, sem tool_calls
    C-->>U: "Débito energia, crédito bancos"
```

**Execução segura: todo erro vira observação**

```mermaid
flowchart TD
    TC["tool_call do modelo"] --> E{"A ferramenta existe?"}
    E -- não --> O1["ERRO: não existe;<br/>lista as disponíveis"]
    E -- sim --> V{"Argumentos passam<br/>no schema?"}
    V -- não --> O2["ERRO: campo X, regra Y"]
    V -- sim --> X["Executa"]
    X -->|"ok"| OK["ToolMessage com o resultado"]
    X -->|"ErroFerramenta"| O3["ERRO acionável:<br/>'consulte o plano'"]
    X -->|"ErroTransitorio"| T{"Tentativas < máx?"}
    T -- sim --> W["espera crescente"] --> X
    T -- não --> O4["ERRO: falhou após N tentativas"]
    O1 & O2 & O3 & O4 --> S["ToolMessage status=error<br/>volta ao modelo"]
    S --> L{"erros seguidos >= máx?"}
    L -- sim --> P["Para o loop"]
    L -- não --> M["Modelo corrige e tenta de novo"]
```

## Conceitos centrais

**1. Três formas de descrever uma ferramenta**

| Forma | Como | Quando |
|---|---|---|
| `@tool(parse_docstring=True)` | nome, tipos e docstring da função viram o schema; a seção `Args:` descreve cada parâmetro | ferramenta simples |
| `@tool(args_schema=Modelo)` (Pydantic) | restrições no próprio schema: `gt=0`, `pattern=r"^\d\.\d\.\d{2}$"` | limitar o que o modelo pode enviar |
| JSON Schema à mão, `strict: true` | exige `additionalProperties: false` e todos os campos em `required`; campo opcional vira `["string","null"]` | contrato rígido com a API da OpenAI |

Regra: **quanto menos liberdade o modelo tem, menos erros ele comete**. Mesmo assim a ferramenta confere a regra de negócio dentro da função (a conta existe?), porque o schema valida o formato, não o significado.

**2. O ciclo do function calling**
`llm.bind_tools(ferramentas)` → resposta com `tool_calls` (sem resultado) → o código executa cada chamada → `ToolMessage` com o mesmo `tool_call_id` → nova chamada ao modelo. Sem o `id` certo, a API recusa a conversa.

**3. Seleção de ferramentas**
- O modelo escolhe pela **nome e descrição**. Descrição vaga confunde quando há ferramentas parecidas (consultar × registrar × estornar).
- "Nenhuma ferramenta" também é uma escolha correta (pergunta conceitual).
- `tool_choice`: `"auto"` (padrão), `"required"`, nome da ferramenta (força) ou `"none"`. Forçar faz o modelo chamar ferramenta **até quando não faz sentido**.
- `parallel_tool_calls=False`: uma chamada por vez. Desligar para ferramentas que **escrevem**.
- Orientação da OpenAI: menos de 20 ferramentas por turno.

**4. Os quatro erros e o que fazer com cada um**

| Erro | Exemplo | Reação |
|---|---|---|
| Argumento inválido | `valor=-890` ou `"oitocentos"` | `ValidationError` → observação com o campo e a regra |
| Falha da ferramenta | conta 9.9.99 não existe | `ErroFerramenta` → observação acionável ("consulte o plano") |
| Ferramenta inexistente | o modelo inventou um nome | observação listando as disponíveis |
| Falha temporária | timeout, limite de uso | **repetir** com espera crescente (backoff) até N tentativas |

- Regra de ouro: o erro vira `ToolMessage(status="error")`, **nunca exceção que derruba o loop**. Não devolver a pilha inteira nem dado sensível.
- Repetir só o que é temporário. Repetir argumento inválido dá o mesmo resultado.
- `erros_seguidos >= max_erros` é critério de parada: sem ele, um modelo teimoso repete o erro até acabar o orçamento.

## Exercício AccountingAgent 0.3
1. **TODO 1:** `EstornoArgs` (`numero` inteiro > 0, `motivo` com no mínimo 5 caracteres) + docstring dizendo **quando** usar.
2. **TODO 2:** `executar_com_seguranca`, que sempre devolve `ToolMessage` e trata os 4 erros.
3. **TODO 3:** loop com parada por erros seguidos.
4. 8 testes com `ModeloSimulado`, sem API; depois rodar com `gpt-6-luna` e comparar o rastro.

## Ligação com o que eu já fiz
- O `accounting-agent` v0.4 já tem `ErroFerramenta`, nova tentativa e `--simular-falha`. Na Aula 3 dá para conferir se ele separa erro temporário de definitivo.
- A seção 7 do `Aula02_01` (contas como `Literal`) é a mesma ideia do `args_schema`: fechar no schema o que o modelo pode mandar.

## Armadilhas
- Confiar no schema para regra de negócio.
- `tool_choice="required"` ligado o tempo todo.
- Chamadas em paralelo em ferramenta que grava (dois lançamentos ao mesmo tempo).
- Repetir erro definitivo com backoff (gasta tempo e token sem chance de dar certo).

## Perguntas de revisão
1. O que muda se a descrição de `registrar_lancamento` não disser "só use depois de consultar o plano"?
2. Por que `valor` tem `gt=0` no schema e a função ainda confere as contas?
3. Por que `ToolMessage` com `status="error"` é melhor do que tirar a chamada da conversa?
4. Quais erros do AccountingAgent são temporários e quais são definitivos?
5. Quando parar e chamar um humano em vez de devolver o erro ao modelo?
