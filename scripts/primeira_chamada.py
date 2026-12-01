"""Primeira interação da Aula 1, dentro do projeto."""
from langchain_core.prompts import ChatPromptTemplate

from accounting_agent.config import carregar, exigir_chave
from accounting_agent.llm.cliente import criar_llm

cfg = carregar()
exigir_chave()
prompt = ChatPromptTemplate.from_messages([("system", "Você é um contador."), ("human", "Classifique: {descricao}")])
chain = prompt | criar_llm(cfg.modelo)
resposta = chain.invoke({"descricao": "papel e toner, R$ 480"})
print("Modelo:", cfg.modelo)
print(resposta.text)
