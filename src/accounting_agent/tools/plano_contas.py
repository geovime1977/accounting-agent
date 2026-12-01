"""Plano de contas do desafio. O agente só o conhece por ferramenta, nunca pelo prompt."""
import unicodedata

PLANO_DE_CONTAS = {
    "1.1.1": ("Caixa", "Ativo"),
    "1.1.2": ("Bancos conta movimento", "Ativo"),
    "1.1.3": ("Clientes (duplicatas a receber)", "Ativo"),
    "2.1.1": ("Fornecedores", "Passivo"),
    "3.1.1": ("Receita de serviços", "Receita"),
    "4.1.1": ("Despesa com material de escritório", "Despesa"),
    "4.1.2": ("Despesa com aluguel", "Despesa"),
}


def _normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sem_acento.lower().strip()


def consultar(termo: str = "", grupo: str = "") -> list[dict]:
    t, g = _normalizar(termo), _normalizar(grupo)
    return [
        {"codigo": codigo, "conta": nome, "grupo": grp}
        for codigo, (nome, grp) in PLANO_DE_CONTAS.items()
        if (not t or t in _normalizar(nome)) and (not g or g == _normalizar(grp))
    ]
