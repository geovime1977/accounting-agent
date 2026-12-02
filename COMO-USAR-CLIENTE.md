# AccountingAgent 0.4: guia de uso

Recebe uma operação contábil escrita em português e devolve o lançamento em partidas dobradas, conferido por código. Todo lançamento sai como "pendente de conferência humana". Projeto do curso Engenharia de Agentes em Produção (I2A2).

## Como usar

No Terminal, dentro da pasta do projeto:

    uv run accounting-agent 'Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.'

Use aspas simples: com aspas duplas o terminal interpreta o "$" de "R$".

## O que aparece

1. O plano de etapas, antes de qualquer ação.
2. Cada ferramenta chamada e o resultado.
3. O lançamento: débito, crédito, valor, histórico e justificativa.
4. A situação final: registrado, encerrado sem lançamento (falta dado ou não há conta adequada) ou limite atingido.

## Limites

O código confere soma, conta existente e valor citado. Não garante que a conta escolhida seja a certa para o fato: isso é conferência humana. Só conhece o plano de contas do desafio (7 contas).
