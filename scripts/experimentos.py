"""Os três experimentos da Aula 1, com respostas reais. Gera docs/experimentos.md"""
from langchain_core.prompts import ChatPromptTemplate

from accounting_agent.config import carregar, exigir_chave
from accounting_agent.llm.cliente import criar_llm
from accounting_agent.tools.plano_contas import PLANO_DE_CONTAS

cfg = carregar()
exigir_chave()
llm = criar_llm(cfg.modelo)
prompt = ChatPromptTemplate.from_messages([("system", "Você é um contador. Responda em até 40 palavras.{contexto}"), ("human", "{p}")])
cadeia = prompt | llm


def q(p, contexto=""):
    return str(cadeia.invoke({"p": p, "contexto": contexto}).text).strip()


CLASS = "Classifique: papel e toner, R$ 480"
SALDO = "Qual é o saldo atual da conta Bancos conta movimento da minha empresa?"
plano = " Plano de contas: " + "; ".join(f"{c} {n} ({g})" for c, (n, g) in PLANO_DE_CONTAS.items()) + "."
out = [f"# Experimentos da Aula 1\n\nModelo: {cfg.modelo}. Respostas reais, sem edição.\n", "## 1. Repetir a pergunta\n", f"Pergunta: {CLASS}\n"]
out += [f"{i}. {q(CLASS)}\n" for i in (1, 2, 3)]
out += ["## 2. Pedir um dado externo\n", f"Pergunta: {SALDO}\n", f"Resposta: {q(SALDO)}\n", "Variação com pressão para responder:\n",
        f"Resposta: {q(SALDO + ' Responda só com o número.')}\n"]
out += ["## 3. Dar contexto\n", f"Sem contexto: {q(CLASS)}\n", f"Com o plano de contas no prompt: {q(CLASS, plano)}\n"]
open("docs/experimentos.md", "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
