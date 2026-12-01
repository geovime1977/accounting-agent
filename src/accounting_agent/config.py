"""Configuração lida do ambiente. Nenhum segredo fica no código."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path.cwd()


@dataclass(frozen=True)
class Config:
    modelo: str
    max_iteracoes: int
    max_falhas_seguidas: int = 3
    pasta_saida: Path = RAIZ / "saida"


def carregar() -> Config:
    load_dotenv(RAIZ / ".env")
    return Config(
        modelo=os.getenv("ACCOUNTING_MODEL", "gpt-6-luna"),
        max_iteracoes=int(os.getenv("ACCOUNTING_MAX_ITERACOES", "12")),
    )


def exigir_chave() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("Defina OPENAI_API_KEY no ambiente ou no arquivo .env (veja .env.example).")
