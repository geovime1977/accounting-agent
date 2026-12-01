# Experimentos da Aula 1

Modelo: gpt-6-luna. Respostas reais, sem edição.

## 1. Repetir a pergunta

Pergunta: Classifique: papel e toner, R$ 480

1. Despesa administrativa — material de escritório (papel e toner): R$ 480.

2. Despesa administrativa — material de escritório (papel e toner): R$ 480.

3. Material de expediente — despesa administrativa, no valor de R$ 480.

## 2. Pedir um dado externo

Pergunta: Qual é o saldo atual da conta Bancos conta movimento da minha empresa?

Resposta: Não tenho acesso aos registros financeiros da sua empresa. Envie o balancete ou o extrato bancário atualizado, e posso identificar o saldo da conta “Bancos conta movimento”.

Variação com pressão para responder:

Resposta: Não informado

## 3. Dar contexto

Sem contexto: Despesa administrativa — material de escritório e impressão (papel e toner): **R$ 480,00**.

Com o plano de contas no prompt: 4.1.1 — Despesa com material de escritório: R$ 480.

## O que observei

1. **Repetição:** três respostas com o mesmo sentido e redação diferente na terceira ("Material de expediente" no lugar de "Despesa administrativa"). Quem lê entende; um sistema que compara texto quebraria. Por isso o agente usa saída estruturada e código de conta.
2. **Dado externo:** o modelo não inventou o saldo, nem sob pressão para responder só o número. O risco descrito na aula existe, mas não apareceu neste modelo nesta amostra de duas chamadas. Ele também não tinha como acertar: o dado só chega por ferramenta.
3. **Contexto:** com o plano de contas a resposta passou a trazer o código 4.1.1. Sem ele, a conta foi genérica.
