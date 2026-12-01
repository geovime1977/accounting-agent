"""Validação determinística. O LLM propõe; este código decide se o lançamento é aceito."""
import re
from decimal import Decimal, InvalidOperation

from ..modelos import Lancamento
from .plano_contas import PLANO_DE_CONTAS

_VALOR = re.compile(r"R\$\s*(\d{1,3}(?:\.\d{3})+(?:,\d{1,2})?|\d+(?:,\d{1,2})?)", re.IGNORECASE)


def valores_no_texto(texto: str) -> list[Decimal]:
    achados = []
    for bruto in _VALOR.findall(texto):
        try:
            achados.append(Decimal(bruto.replace(".", "").replace(",", ".")))
        except InvalidOperation:
            continue
    return achados


def validar(lancamento: Lancamento, operacao: str) -> list[str]:
    """Devolve a lista de erros. Lista vazia significa lançamento válido."""
    erros: list[str] = []
    debitos = [p for p in lancamento.partidas if p.tipo == "debito"]
    creditos = [p for p in lancamento.partidas if p.tipo == "credito"]

    if not debitos:
        erros.append("Falta ao menos uma partida de débito.")
    if not creditos:
        erros.append("Falta ao menos uma partida de crédito.")

    for p in lancamento.partidas:
        if p.conta not in PLANO_DE_CONTAS:
            erros.append(f"A conta {p.conta!r} não existe no plano de contas.")
        if not p.valor.is_finite() or p.valor <= 0:
            erros.append(f"Valor inválido na conta {p.conta}: {p.valor}.")
        elif p.valor != p.valor.quantize(Decimal("0.01")):
            erros.append(f"Valor com mais de duas casas decimais na conta {p.conta}: {p.valor}.")

    repetidas = {p.conta for p in debitos} & {p.conta for p in creditos}
    if repetidas:
        erros.append(f"Conta no débito e no crédito ao mesmo tempo: {', '.join(sorted(repetidas))}.")

    total_d = sum((p.valor for p in debitos), Decimal(0))
    total_c = sum((p.valor for p in creditos), Decimal(0))
    if total_d != total_c:
        erros.append(f"Débitos ({total_d}) diferentes de créditos ({total_c}).")

    citados = valores_no_texto(operacao)
    if not citados:
        erros.append("A operação não informa valor em R$. Não é permitido estimar.")
    elif total_d not in citados:
        erros.append(f"O total {total_d} não aparece na operação informada pelo usuário.")

    if len(lancamento.historico.strip()) < 10:
        erros.append("Histórico ausente ou curto demais.")
    if len(lancamento.justificativa.strip()) < 10:
        erros.append("Justificativa ausente ou curta demais.")
    return erros
