"""Percorre o plano em código: marca cada etapa conforme as ferramentas são executadas."""
from dataclasses import dataclass, field

from ..modelos import Etapa


@dataclass
class Andamento:
    etapas: list[Etapa]
    feitas: set[int] = field(default_factory=set)
    falhas: dict[int, int] = field(default_factory=dict)

    def _proxima(self, ferramenta: str) -> int | None:
        return next((i for i, e in enumerate(self.etapas) if i not in self.feitas and e.ferramenta == ferramenta), None)

    def marcar(self, ferramenta: str, ok: bool) -> str | None:
        """Devolve o texto do progresso quando a ferramenta corresponde a uma etapa pendente."""
        i = self._proxima(ferramenta)
        if i is None:
            return None
        if not ok:
            self.falhas[i] = self.falhas.get(i, 0) + 1
            return f"etapa {i + 1} falhou ({self.falhas[i]}x); segue pendente"
        self.feitas.add(i)
        # etapa sem ferramenta é raciocínio: conta como feita quando a etapa seguinte com ferramenta conclui
        self.feitas.update(j for j in range(i) if self.etapas[j].ferramenta == "nenhuma")
        return f"etapa {i + 1} concluída ({len(self.feitas)} de {len(self.etapas)})"

    def concluir_raciocinio(self) -> None:
        self.feitas.update(i for i, e in enumerate(self.etapas) if e.ferramenta == "nenhuma")

    @property
    def pendentes(self) -> list[int]:
        return [i + 1 for i in range(len(self.etapas)) if i not in self.feitas]
