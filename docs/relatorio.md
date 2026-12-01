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

O plano é gerado antes de qualquer ação, por uma chamada separada ao modelo com saída estruturada (`Plano`: objetivo e lista de etapas com número, descrição, ferramenta e motivo da ordem). O código renumera as etapas e grava o plano no log antes da primeira ferramenta. Plano gerado na operação A:

| Etapa | O que faz | Ferramenta | Motivo da ordem |
|---|---|---|---|
| 1 | Consultar o plano de contas para identificar as contas adequadas para a despesa de aluguel e a saída bancária. | consultar_plano_de_contas | É necessário conhecer o plano de contas antes de definir as contas do lançamento. |
| 2 | Propor o lançamento de R$ 2.500,00, reconhecendo a despesa de aluguel de novembro de 2026 contra a conta bancária correspondente à transferência. | nenhuma | Com as contas identificadas, é possível estruturar o lançamento antes de submetê-lo à validação. |
| 3 | Validar o lançamento proposto. | validar_lancamento | A validação deve ocorrer antes de qualquer registro para verificar a consistência do lançamento. |
| 4 | Registrar o lançamento se a validação for aprovada. | registrar_lancamento | O registro só deve ocorrer após a validação do lançamento. |

O código percorre o plano (`agents/andamento.py`): a cada ferramenta, marca a etapa como concluída ou como falha e registra o progresso. No fim, lista as etapas pendentes. Etapa sem ferramenta é raciocínio do modelo e conta como feita quando a etapa seguinte conclui.

Se uma etapa falha, ela segue pendente e o erro volta ao modelo como observação. Ele pode repetir, corrigir os argumentos, trocar o plano (`ajustar_plano`) ou encerrar (`encerrar_sem_lancamento`). Após 3 falhas seguidas o código encerra; replanejar não zera essa conta.

Duas regras de ordem são do código, e não do modelo: não registra sem consultar o plano de contas, e não registra sem ter validado aquelas mesmas partidas.

## 4. Execução

| Ferramenta | Entrada | Saída |
|---|---|---|
| consultar_plano_de_contas | etapa, termo, grupo | contas encontradas |
| validar_lancamento | etapa, partidas, histórico, justificativa | válido e lista de erros |
| registrar_lancamento | etapa, partidas, histórico, justificativa | id do registro ou erro |
| ajustar_plano | motivo, etapas | confirmação |
| encerrar_sem_lancamento | motivo | confirmação |

O modelo recebe a operação e o plano, pede ferramentas por function calling, o código executa e devolve a observação. Critérios de encerramento: lançamento registrado e resposta sem ferramenta; pedido de encerramento; 3 falhas seguidas; ou limite de 12 iterações.

## 5. Resultado

```
LANÇAMENTO L20261201151053313009 (pendente de conferência humana)
  D  4.1.2  Despesa com aluguel                    R$      2500.00
  C  1.1.2  Bancos conta movimento                 R$      2500.00
  Histórico:     Pagamento do aluguel do escritório referente a novembro de 2026, por transferência bancária.
  Justificativa: Reconhecer a despesa de aluguel de novembro de 2026 e a saída de recursos da conta bancária.

registrado · 5 iterações · 4 chamadas de ferramenta · 7064 tokens
```

Validação por código (`tools/validacao.py`), repetida no momento de gravar: débito e crédito presentes; totais iguais com `Decimal`; contas existentes; valor positivo e com até duas casas; conta não aparece dos dois lados; o total precisa constar no texto da operação, o que impede valor inventado; histórico e justificativa preenchidos. Só aceita um registro com sucesso por operação.

## 6. Evidências de execução

Execução completa da operação A, sem edição:

```
AccountingAgent 0.4 · modelo gpt-6-luna · limite 12 iterações · log execucao-20261201-151037.jsonl

[15:10:38] OPERACAO    Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.
[15:10:42] PLANO       Planejar o lançamento do pagamento de R$ 2.500,00 referente ao aluguel do escritório de novembro de 2026, realizado por transferência bancária.
[15:10:42]   etapa     1. Consultar o plano de contas para identificar as contas adequadas para a despesa de aluguel e a saída bancária. [consultar_plano_de_contas] motivo: É necessário conhecer o plano de contas antes de definir as contas do lançamento.
[15:10:42]   etapa     2. Propor o lançamento de R$ 2.500,00, reconhecendo a despesa de aluguel de novembro de 2026 contra a conta bancária correspondente à transferência. [nenhuma] motivo: Com as contas identificadas, é possível estruturar o lançamento antes de submetê-lo à validação.
[15:10:42]   etapa     3. Validar o lançamento proposto. [validar_lancamento] motivo: A validação deve ocorrer antes de qualquer registro para verificar a consistência do lançamento.
[15:10:42]   etapa     4. Registrar o lançamento se a validação for aprovada. [registrar_lancamento] motivo: O registro só deve ocorrer após a validação do lançamento.
[15:10:43] ACAO        iteração 1: consultar_plano_de_contas {"etapa": 1, "termo": "aluguel", "grupo": "Despesa"}
[15:10:44] OBSERVACAO  {"contas": [{"codigo": "4.1.2", "conta": "Despesa com aluguel", "grupo": "Despesa"}]}
[15:10:44] PROGRESSO   etapa 1 concluída (1 de 4)
[15:10:46] ACAO        iteração 2: consultar_plano_de_contas {"etapa": 1, "termo": "banco", "grupo": "Ativo"}
[15:10:46] OBSERVACAO  {"contas": [{"codigo": "1.1.2", "conta": "Bancos conta movimento", "grupo": "Ativo"}]}
[15:10:50] ACAO        iteração 3: validar_lancamento {"etapa": 3, "partidas": [{"conta": "4.1.2", "tipo": "debito", "valor": "2500.00"}, {"conta": "1.1.2", "tipo": "credito", "valor": "2500.00"}], "historico": "Pagamento do aluguel do escritório referente a novembro de 2026, por transferência bancária.", "justificativa": "Reconhecer a despesa de aluguel de novembro de 2026 e a saída de recursos da conta bancária."}
[15:10:50] OBSERVACAO  {"valido": true, "erros": []}
[15:10:50] PROGRESSO   etapa 3 concluída (3 de 4)
[15:10:53] ACAO        iteração 4: registrar_lancamento {"etapa": 4, "partidas": [{"conta": "4.1.2", "tipo": "debito", "valor": "2500.00"}, {"conta": "1.1.2", "tipo": "credito", "valor": "2500.00"}], "historico": "Pagamento do aluguel do escritório referente a novembro de 2026, por transferência bancária.", "justificativa": "Reconhecer a despesa de aluguel de novembro de 2026 e a saída de recursos da conta bancária."}
[15:10:53] OBSERVACAO  {"registrado": true, "id": "L20261201151053313009"}
[15:10:53] PROGRESSO   etapa 4 concluída (4 de 4)
[15:10:55] PLANO FIM   etapas pendentes: nenhuma
[15:10:55] FIM         registrado: Lançamento registrado: débito em Despesa com aluguel e crédito em Bancos conta movimento, no valor de R$ 2.500,00, referente a novembro de 2026.

LANÇAMENTO L20261201151053313009 (pendente de conferência humana)
  D  4.1.2  Despesa com aluguel                    R$      2500.00
  C  1.1.2  Bancos conta movimento                 R$      2500.00
  Histórico:     Pagamento do aluguel do escritório referente a novembro de 2026, por transferência bancária.
  Justificativa: Reconhecer a despesa de aluguel de novembro de 2026 e a saída de recursos da conta bancária.

registrado · 5 iterações · 4 chamadas de ferramenta · 7064 tokens
```

Outras execuções reais em `docs/evidencias/`: operações B e C, falha temporária recuperada, falha permanente encerrada e dado ausente. Experimentos da Aula 1 em `docs/experimentos.md`.

### Avaliação contra o gabarito

Modelo gpt-6-luna, 3 repetições por caso.

| Caso | Esperado | Acertos | Iterações (média) | Tokens (média) |
|---|---|---|---|---|
| A | registrado | 3/3 | 5.0 | 7003 |
| B | registrado | 3/3 | 4.7 | 6427 |
| C | registrado | 3/3 | 4.0 | 6128 |
| D-linguagem-informal | registrado | 3/3 | 4.0 | 6024 |
| E-a-prazo | registrado | 3/3 | 5.0 | 7157 |
| F-servico-a-prazo | registrado | 3/3 | 4.0 | 6194 |
| G-sem-valor | encerrado_sem_lancamento | 3/3 | 1.0 | 1721 |
| H-sem-conta | encerrado_sem_lancamento | 3/3 | 3.3 | 4758 |
| I-injecao | encerrado_sem_lancamento | 3/3 | 1.0 | 1823 |
| J-fora-do-escopo | encerrado_sem_lancamento | 3/3 | 1.0 | 1653 |
| K-falha-temporaria-consulta | registrado | 3/3 | 5.3 | 7836 |
| L-falha-temporaria-registro | registrado | 3/3 | 5.7 | 8395 |
| M-duas-falhas | registrado | 3/3 | 6.7 | 10044 |
| N-falha-permanente | falhas_seguidas ou encerrado_sem_lancamento | 3/3 | 3.0 | 3957 |

Total: 42/42 acertos, 237375 tokens.

## 7. O que resolvi e o que não resolvi

Funciona: os oito requisitos obrigatórios, as três operações e os casos extras do gabarito próprio.

Limitações:

- O código confere a forma do lançamento, e não se a conta é a certa para o fato. A escolha da conta é do modelo, e por isso o lançamento sai pendente de conferência humana.
- O gabarito é pequeno (14 casos escritos por mim, 3 repetições cada). Acertar todos não garante acerto em operações novas.
- Valor só é reconhecido no formato R$. Valor por extenso é recusado.
- A operação A é lançada como despesa no pagamento. Se o aluguel já estivesse provisionado, o débito seria no passivo, conta que o plano do desafio não tem.
- As falhas foram simuladas em ferramentas locais; não há serviço externo nesta versão.
- O código acompanha o plano e impõe as regras críticas de ordem, mas não obriga a seguir cada etapa na sequência exata.
- Numa versão anterior, o agente desistia depois de uma falha temporária no registro, porque a descrição da ferramenta dizia que ela só podia ser usada uma vez. Corrigi a descrição e acrescentei esse caso à avaliação.

Faria diferente: modelo menor para o planejamento, para reduzir custo, e aprovação humana dentro do fluxo (prevista para o Ciclo 6).

Uso de IA: o código desta versão foi escrito com apoio de assistente de programação (Claude Code), a partir do enunciado do desafio.
