from langchain_openai import ChatOpenAI


def criar_llm(modelo: str) -> ChatOpenAI:
    return ChatOpenAI(model=modelo, timeout=60, max_retries=2)
