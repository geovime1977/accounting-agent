"""Estruturas de dados trocadas entre o LLM e o código."""
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


class Etapa(BaseModel):
    numero: int = Field(description="Ordem da etapa, começando em 1")
    descricao: str = Field(description="O que será feito nesta etapa")
    ferramenta: Literal[
        "consultar_plano_de_contas", "validar_lancamento", "registrar_lancamento", "nenhuma"
    ] = Field(description="Ferramenta que a etapa pretende usar")
    motivo: str = Field(description="Por que a etapa vem nesta ordem")


class Plano(BaseModel):
    objetivo: str
    etapas: list[Etapa] = Field(min_length=2, max_length=8)


class Partida(BaseModel):
    conta: str = Field(description="Código da conta no plano de contas, ex.: 1.1.1")
    tipo: Literal["debito", "credito"]
    valor: Decimal = Field(description="Valor em reais, ponto como separador decimal, ex.: 2500.00")


class Lancamento(BaseModel):
    partidas: list[Partida] = Field(description="Ao menos um débito e um crédito")
    historico: str = Field(description="Histórico do lançamento, com competência quando informada")
    justificativa: str = Field(description="Uma ou duas frases explicando débito e crédito")
