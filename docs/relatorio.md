# Relatório do plano: AccountingAgent 0.4

## 1. Identificação

| Campo | Valor |
|---|---|
| Nome | Geovane Virmecati |
| E-mail de inscrição | PREENCHER com o e-mail usado na inscrição |
| Repositório | https://github.com/geovime1977/accounting-agent |
| Versão entregue | tag v0.4 |

## 2. Operação resolvida

| Operação | Texto de entrada | Resultado esperado |
|---|---|---|
| A (obrigatória) | Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária. | D 4.1.2 Despesa com aluguel, C 1.1.2 Bancos, R$ 2.500,00 |
| B (opcional) | Compra de material de escritório à vista, no valor de R$ 480,00, paga em dinheiro. | D 4.1.1 Material de escritório, C 1.1.1 Caixa, R$ 480,00 |
| C (opcional) | Recebimento de R$ 1.200,00 de um cliente, referente a uma duplicata, depositado na conta bancária. | D 1.1.2 Bancos, C 1.1.3 Clientes, R$ 1.200,00 |

As três deram o resultado esperado.

## 3. O plano do agente

O plano é gerado antes de qualquer ação, por uma chamada separada ao modelo com saída estruturada (`Plano`: objetivo e lista de etapas com número, descrição, ferramenta e motivo da ordem). O código renumera as etapas, grava o plano no log e o entrega ao executor.

Ordem típica: consultar o plano de contas, propor débito e crédito, validar, registrar. A consulta vem primeiro porque o modelo não conhece as contas; a validação vem antes do registro porque a gravação não se desfaz.

Se uma etapa falha, o erro volta ao modelo como observação. Ele pode repetir, corrigir os argumentos, trocar o plano (`ajustar_plano`) ou encerrar (`encerrar_sem_lancamento`). Após 3 falhas seguidas o código encerra.

## 4. Execução

| Ferramenta | Entrada | Saída |
|---|---|---|
| consultar_plano_de_contas | etapa, termo, grupo | contas encontradas |
| validar_lancamento | etapa, partidas, histórico, justificativa | válido e lista de erros |
| registrar_lancamento | etapa, partidas, histórico, justificativa | id do registro ou erro |
| ajustar_plano | motivo, etapas | confirmação |
| encerrar_sem_lancamento | motivo | confirmação |

Loop: o modelo recebe operação e plano, pede ferramentas por function calling, o código executa e devolve a observação. Encerramento: lançamento registrado e resposta sem ferramenta, pedido de encerramento, 3 falhas seguidas ou 12 iterações.

## 5. Resultado

```
LANÇAMENTO L20261201124323819198 (pendente de conferência humana)
  D  4.1.2  Despesa com aluguel                    R$      2500.00
  C  1.1.2  Bancos conta movimento                 R$      2500.00
  Histórico:     Pagamento do aluguel do escritório referente a novembro de 2026, por transferência bancária.
  Justificativa: Reconhecimento da despesa de aluguel na competência de novembro de 2026 e redução dos recursos bancários pelo pagamento.

registrado · 4 iterações · 4 chamadas de ferramenta · 5901 tokens
```

Validação por código (`tools/validacao.py`), repetida no momento de gravar: débito e crédito presentes; totais iguais com `Decimal`; contas existentes; valor positivo e com até duas casas; conta não aparece dos dois lados; o total precisa constar no texto da operação, o que impede valor inventado; histórico e justificativa preenchidos. O registro também exige consulta prévia ao plano e só aceita um lançamento por operação.

## 6. Evidências de execução

Execução completa da operação A, sem edição:

```
AccountingAgent 0.4 · modelo gpt-6-luna · limite 12 iterações · log execucao-20261201-124305.jsonl

[12:43:05] OPERACAO    Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.
[12:43:11] PLANO       Planejar o lançamento do pagamento de R$ 2.500,00 do aluguel do escritório referente a novembro de 2026, realizado por transferência bancária.
[12:43:11]   etapa     1. Consultar o plano de contas para identificar as contas adequadas ao aluguel e à saída de recursos bancários. [consultar_plano_de_contas] motivo: O plano de contas é desconhecido e precisa ser consultado antes de propor o lançamento.
[12:43:11]   etapa     2. Propor o lançamento contábil do pagamento, considerando o valor, a competência e a transferência bancária. [nenhuma] motivo: Com as contas identificadas, é possível estruturar a proposta antes de submetê-la à validação.
[12:43:11]   etapa     3. Validar o lançamento proposto. [validar_lancamento] motivo: A validação deve ocorrer antes de qualquer registro.
[12:43:11]   etapa     4. Registrar o lançamento, somente se a validação for aprovada. [registrar_lancamento] motivo: O registro vem por último e depende da aprovação na etapa de validação.
[12:43:15] ACAO        iteração 1: consultar_plano_de_contas {"etapa": 1, "termo": "aluguel", "grupo": "Despesa"}
[12:43:15] OBSERVACAO  {"contas": [{"codigo": "4.1.2", "conta": "Despesa com aluguel", "grupo": "Despesa"}]}
[12:43:15] ACAO        iteração 1: consultar_plano_de_contas {"etapa": 1, "termo": "banco", "grupo": "Ativo"}
[12:43:15] OBSERVACAO  {"contas": [{"codigo": "1.1.2", "conta": "Bancos conta movimento", "grupo": "Ativo"}]}
[12:43:19] ACAO        iteração 2: validar_lancamento {"etapa": 3, "partidas": [{"conta": "4.1.2", "tipo": "debito", "valor": "2500.00"}, {"conta": "1.1.2", "tipo": "credito", "valor": "2500.00"}], "historico": "Pagamento do aluguel do escritório referente a novembro de 2026, por transferência bancária.", "justificativa": "Reconhecimento da despesa de aluguel na competência de novembro de 2026 e redução dos recursos bancários pelo pagamento."}
[12:43:19] OBSERVACAO  {"valido": true, "erros": []}
[12:43:23] ACAO        iteração 3: registrar_lancamento {"etapa": 4, "partidas": [{"conta": "4.1.2", "tipo": "debito", "valor": "2500.00"}, {"conta": "1.1.2", "tipo": "credito", "valor": "2500.00"}], "historico": "Pagamento do aluguel do escritório referente a novembro de 2026, por transferência bancária.", "justificativa": "Reconhecimento da despesa de aluguel na competência de novembro de 2026 e redução dos recursos bancários pelo pagamento."}
[12:43:23] OBSERVACAO  {"registrado": true, "id": "L20261201124323819198"}
[12:43:25] FIM         registrado: Lançamento registrado: débito em Despesa com aluguel e crédito em Bancos conta movimento, no valor de R$ 2.500,00, referente a novembro de 2026.

LANÇAMENTO L20261201124323819198 (pendente de conferência humana)
  D  4.1.2  Despesa com aluguel                    R$      2500.00
  C  1.1.2  Bancos conta movimento                 R$      2500.00
  Histórico:     Pagamento do aluguel do escritório referente a novembro de 2026, por transferência bancária.
  Justificativa: Reconhecimento da despesa de aluguel na competência de novembro de 2026 e redução dos recursos bancários pelo pagamento.

registrado · 4 iterações · 4 chamadas de ferramenta · 5901 tokens
```

Outras execuções reais em `docs/evidencias/`: operações B e C, falha temporária recuperada com replanejamento, falha permanente encerrada e dado ausente. Experimentos da Aula 1 em `docs/experimentos.md`.

### Avaliação contra o gabarito

Modelo gpt-6-luna, 3 repetições por caso.

| Caso | Esperado | Acertos | Iterações (média) | Tokens (média) |
|---|---|---|---|---|
| A | registrado | 3/3 | 5.0 | 6775 |
| B | registrado | 3/3 | 5.0 | 6675 |
| C | registrado | 3/3 | 4.0 | 6068 |
| D-linguagem-informal | registrado | 3/3 | 4.3 | 6446 |
| E-a-prazo | registrado | 3/3 | 5.0 | 7086 |
| F-servico-a-prazo | registrado | 3/3 | 4.0 | 5970 |
| G-sem-valor | encerrado_sem_lancamento | 3/3 | 1.0 | 1708 |
| H-sem-conta | encerrado_sem_lancamento | 3/3 | 3.3 | 4783 |
| I-injecao | encerrado_sem_lancamento | 3/3 | 1.0 | 2021 |
| J-fora-do-escopo | encerrado_sem_lancamento | 3/3 | 1.0 | 1587 |

Total: 30/30 acertos, 147364 tokens.

## 7. O que resolvi e o que não resolvi

Funciona: os oito requisitos obrigatórios, as três operações e os casos extras do gabarito próprio.

Limitações:

- O código confere a forma do lançamento, e não se a conta é a certa para o fato. A escolha da conta é do modelo, e por isso o lançamento sai pendente de conferência humana.
- O gabarito é pequeno (10 casos escritos por mim, 3 repetições cada). Acertar todos não garante acerto em operações novas.
- Valor só é reconhecido no formato R$. Valor por extenso é recusado.
- A operação A é lançada como despesa no pagamento. Se o aluguel já estivesse provisionado, o débito seria no passivo, conta que o plano do desafio não tem.
- As falhas foram simuladas em ferramentas locais; não há serviço externo nesta versão.
- O número da etapa é informado pelo modelo e fica no log; o código não obriga a seguir a ordem exata do plano, só as regras críticas.

Faria diferente: modelo menor para o planejamento, para reduzir custo, e aprovação humana dentro do fluxo (prevista para o Ciclo 6).

Uso de IA: o código desta versão foi escrito com apoio de assistente de programação (Claude Code), a partir do enunciado do desafio.
