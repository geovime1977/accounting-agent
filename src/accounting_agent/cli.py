import argparse
import json
import sys
from datetime import datetime

from .agents.executor import executar
from .config import carregar, exigir_chave
from .llm.cliente import criar_llm
from .registro import Registro
from .tools.caixa import Caixa


def imprimir_lancamento(lanc: dict) -> None:
    print("\nLANÇAMENTO", lanc["id"], f"({lanc['situacao']})")
    for p in lanc["partidas"]:
        print(f"  {'D' if p['tipo'] == 'debito' else 'C'}  {p['conta']}  {p['nome']:<38} R$ {p['valor']:>12}")
    print("  Histórico:    ", lanc["historico"])
    print("  Justificativa:", lanc["justificativa"])


def main() -> None:
    ap = argparse.ArgumentParser(description="AccountingAgent 0.4")
    ap.add_argument("operacao", help="operação contábil em texto livre")
    ap.add_argument("--simular-falha", action="append", default=[], metavar="FERRAMENTA[:N]",
                    help="faz as N primeiras chamadas da ferramenta falharem (teste de robustez)")
    ap.add_argument("--json", action="store_true", help="imprime também o resultado em JSON")
    a = ap.parse_args()

    cfg = carregar()
    exigir_chave()
    falhas = {}
    for item in a.simular_falha:
        nome, _, n = item.partition(":")
        falhas[nome] = int(n or 1)

    marca = datetime.now().strftime("%Y%m%d-%H%M%S")
    log = cfg.pasta_saida / f"execucao-{marca}.jsonl"
    print(f"AccountingAgent 0.4 · modelo {cfg.modelo} · limite {cfg.max_iteracoes} iterações · log {log.name}\n")
    r = executar(a.operacao, criar_llm(cfg.modelo), cfg, Registro(log),
                 Caixa(a.operacao, cfg.pasta_saida / "diario.jsonl", falhas))
    if r.lancamento:
        imprimir_lancamento(r.lancamento)
    print(f"\n{r.status} · {r.iteracoes} iterações · {len(r.chamadas)} chamadas de ferramenta · {r.tokens} tokens")
    if a.json:
        print(json.dumps(r.lancamento, ensure_ascii=False, indent=2))
    sys.exit(0 if r.status == "registrado" else 1)


if __name__ == "__main__":
    main()
