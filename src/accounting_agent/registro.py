"""Log de execução: terminal e JSONL. É a evidência do que o agente fez."""
import json
from datetime import datetime
from pathlib import Path


class Registro:
    def __init__(self, arquivo: Path | None = None, silencioso: bool = False):
        self.arquivo, self.silencioso, self.eventos = arquivo, silencioso, []
        if arquivo:
            arquivo.parent.mkdir(parents=True, exist_ok=True)

    def __call__(self, tipo: str, texto: str, **dados) -> None:
        evento = {"hora": datetime.now().astimezone().isoformat(timespec="milliseconds"),
                  "tipo": tipo, "texto": texto, **dados}
        self.eventos.append(evento)
        if self.arquivo:
            with self.arquivo.open("a", encoding="utf-8") as f:
                f.write(json.dumps(evento, ensure_ascii=False, default=str) + "\n")
        if not self.silencioso:
            print(f"[{evento['hora'][11:19]}] {tipo:<11} {texto}")
