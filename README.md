# AccountingAgent 0.4

Agente que recebe uma operação contábil em texto livre, planeja, executa com ferramentas e grava um lançamento em partidas dobradas, validado por código. Desafio do Ciclo 1 do curso Engenharia de Agentes em Produção (I2A2 Brasil).

## Como executar

```bash
uv sync
cp .env.example .env        # preencha OPENAI_API_KEY
uv run accounting-agent 'Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.'
```

Use aspas simples: com aspas duplas o terminal interpreta o `$` de `R$`.

Testar a reação a falhas:

```bash
uv run accounting-agent '...' --simular-falha consultar_plano_de_contas:1
```

Testes, avaliação contra gabarito e experimentos da Aula 1 (os dois últimos chamam o modelo):

```bash
uv run pytest
uv run python avaliacao/rodar.py 3
uv run python scripts/experimentos.py
```

## Como funciona

```
texto livre -> planejador (saída estruturada) -> agent loop -> lançamento validado
                                                  |   ^
                                        ferramentas   observação (sucesso ou erro)
```

| Parte | Arquivo | Quem decide |
|---|---|---|
| Plano | `agents/planejador.py` | LLM, em formato `Plano` |
| Loop | `agents/executor.py` | LLM escolhe a ferramenta; o código limita e encerra |
| Andamento do plano | `agents/andamento.py` | código |
| Plano de contas | `tools/plano_contas.py` | código, só por ferramenta |
| Validação | `tools/validacao.py` | código |
| Gravação | `tools/caixa.py` | código, só se a validação passar |

O loop encerra quando: o lançamento foi registrado e o modelo respondeu sem ferramenta; o modelo pediu `encerrar_sem_lancamento`; houve 3 falhas seguidas; ou bateu o limite de iterações (12).

Todo lançamento sai como "pendente de conferência humana".

## Aulas do curso (fichas de estudo e notebooks)

Cada ficha tem fluxogramas (Mermaid, que o GitHub desenha sozinho), conceitos, o que foi feito, armadilhas e perguntas de revisão.

| Aula | Tema | Material |
|---|---|---|
| 1 | O que é um agente inteligente | [ficha](aulas/aula01/FICHA.md) · experimentos em `docs/experimentos.md` |
| 2 | O agent loop e prompts para agentes | [ficha](aulas/aula02/FICHA.md) · [notebooks e resultados](aulas/aula02/README.md) (inclui defesa em camadas contra prompt injection: 7/10 → 10/10) |
| 3 | Tools e function calling | [ficha (prévia, a aula ao vivo começa no próximo encontro)](aulas/aula03/FICHA.md) |

## Estrutura

`src/accounting_agent/` (`llm`, `agents`, `tools`, `skills`, `config.py`), `tests/`, `docs/` (relatório, experimentos, evidências), `avaliacao/` (casos, gabarito e resultado). A pasta `skills` fica reservada para o Ciclo 2.

Licença MIT.

## Exemplos de Uso

### Instalação
```bash
uv venv && uv sync
```

### Executar
```bash
# veja o README ou os arquivos principais do projeto
```

### Benchmark
<!-- TODO: adicionar métricas de desempenho -->

### Caso Real
<!-- TODO: adicionar caso real de aplicação -->
