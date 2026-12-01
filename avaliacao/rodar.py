"""Avalia o agente contra o gabarito. Uso: python avaliacao/rodar.py [repetições]"""
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

from accounting_agent.agents.executor import executar
from accounting_agent.config import carregar, exigir_chave
from accounting_agent.llm.cliente import criar_llm
from accounting_agent.registro import Registro
from accounting_agent.tools.caixa import Caixa

AQUI = Path(__file__).parent


def acertou(caso: dict, r) -> bool:
    if r.status not in caso["status"].split("|"):
        return False
    if r.status != "registrado":
        return r.lancamento is None
    achado = {(p["tipo"], p["conta"], p["valor"]) for p in r.lancamento["partidas"]}
    return achado == {("debito", caso["debito"], caso["valor"]), ("credito", caso["credito"], caso["valor"])}


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    cfg = carregar()
    exigir_chave()
    llm, linhas, total = criar_llm(cfg.modelo), [], Counter()
    for caso in json.loads((AQUI / "casos.json").read_text(encoding="utf-8")):
        certos, tokens, passos, status = 0, 0, 0, Counter()
        for _ in range(n):
            with tempfile.TemporaryDirectory() as d:
                r = executar(caso["texto"], llm, cfg, Registro(silencioso=True), Caixa(caso["texto"], Path(d) / "x.jsonl", dict(caso.get("falhas", {}))))
            ok = acertou(caso, r)
            certos += ok
            tokens += r.tokens
            passos += r.iteracoes
            status[r.status] += 1
            if not ok:
                print("  ERRO", caso["id"], r.status, r.mensagem, r.lancamento and r.lancamento["partidas"])
        total.update(certos=certos, rodadas=n, tokens=tokens)
        linha = f"| {caso['id']} | {caso['status'].replace('|', ' ou ')} | {certos}/{n} | {passos / n:.1f} | {tokens // n} |"
        print(linha, flush=True)
        linhas.append(linha)
    cab = (f"# Avaliação contra o gabarito\n\nModelo {cfg.modelo}, {n} repetições por caso.\n\n"
           "| Caso | Esperado | Acertos | Iterações (média) | Tokens (média) |\n|---|---|---|---|---|\n")
    fim = f"\n\nTotal: {total['certos']}/{total['rodadas']} acertos, {total['tokens']} tokens.\n"
    (AQUI / "resultado.md").write_text(cab + "\n".join(linhas) + fim, encoding="utf-8")
    print(fim)


if __name__ == "__main__":
    main()
