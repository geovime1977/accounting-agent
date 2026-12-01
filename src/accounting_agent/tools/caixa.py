"""Caixa de ferramentas do agente: schemas para function calling e execução controlada."""
import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from langchain_core.tools import BaseTool, tool
from pydantic import ValidationError

from ..modelos import Etapa, Lancamento, Partida
from . import plano_contas, validacao


class FalhaDeFerramenta(RuntimeError):
    """Falha recuperável: volta ao modelo como observação."""


def assinatura(lanc: Lancamento) -> str:
    return str(sorted((p.conta, p.tipo, str(p.valor.normalize())) for p in lanc.partidas))


@dataclass
class Caixa:
    operacao: str
    arquivo_diario: Path
    falhas_simuladas: dict[str, int] = field(default_factory=dict)
    lancamento: dict | None = None
    encerramento: str | None = None
    novo_plano: list[Etapa] | None = None
    consultou_plano: bool = False
    validado: str | None = None  # assinatura das partidas aprovadas pela validação

    def ferramentas(self) -> list[BaseTool]:
        caixa = self

        @tool
        def consultar_plano_de_contas(etapa: int, termo: str = "", grupo: str = "") -> str:
            """Consulta o plano de contas. Sem termo e sem grupo, lista todas as contas.
            termo: parte do nome da conta. grupo: Ativo, Passivo, Receita ou Despesa.
            etapa: número da etapa do plano que esta chamada atende."""
            contas = plano_contas.consultar(termo, grupo)
            caixa.consultou_plano = True
            if not contas:
                return json.dumps({"contas": [], "aviso": "Nada encontrado. Consulte sem filtro para ver todas."},
                                  ensure_ascii=False)
            return json.dumps({"contas": contas}, ensure_ascii=False)

        @tool
        def validar_lancamento(etapa: int, partidas: list[Partida], historico: str, justificativa: str) -> str:
            """Confere uma proposta de lançamento sem gravar: contas, partidas dobradas e valor.
            Use antes de registrar. etapa: número da etapa do plano."""
            lanc = Lancamento(partidas=partidas, historico=historico, justificativa=justificativa)
            erros = validacao.validar(lanc, caixa.operacao)
            caixa.validado = None if erros else assinatura(lanc)
            return json.dumps({"valido": not erros, "erros": erros}, ensure_ascii=False)

        @tool
        def registrar_lancamento(etapa: int, partidas: list[Partida], historico: str, justificativa: str) -> str:
            """Grava o lançamento no diário. A validação roda de novo e recusa dado inválido.
            Aceita um único registro com sucesso por operação. Chamada que falhou não gravou nada:
            pode e deve ser repetida. etapa: número da etapa do plano."""
            if caixa.lancamento:
                raise FalhaDeFerramenta("Já existe lançamento registrado para esta operação.")
            if not caixa.consultou_plano:
                raise FalhaDeFerramenta("Consulte o plano de contas antes de registrar.")
            lanc = Lancamento(partidas=partidas, historico=historico, justificativa=justificativa)
            erros = validacao.validar(lanc, caixa.operacao)
            if not erros and caixa.validado != assinatura(lanc):
                raise FalhaDeFerramenta("Valide estas mesmas partidas com validar_lancamento antes de registrar.")
            if erros:
                raise FalhaDeFerramenta("Lançamento recusado: " + " ".join(erros))
            caixa.lancamento = caixa._gravar(lanc)
            return json.dumps({"registrado": True, "id": caixa.lancamento["id"]}, ensure_ascii=False)

        @tool
        def ajustar_plano(motivo: str, etapas: list[Etapa]) -> str:
            """Substitui o plano quando uma etapa falhou ou a informação mudou."""
            caixa.novo_plano = [Etapa.model_validate(e) for e in etapas]
            return json.dumps({"plano_ajustado": True, "motivo": motivo}, ensure_ascii=False)

        @tool
        def encerrar_sem_lancamento(motivo: str) -> str:
            """Encerra sem lançar quando falta dado, não há conta adequada ou o pedido não é uma operação contábil."""
            if caixa.lancamento:
                raise FalhaDeFerramenta("O lançamento já foi registrado; não cabe encerrar sem lançamento.")
            caixa.encerramento = motivo
            return json.dumps({"encerrado": True}, ensure_ascii=False)

        return [consultar_plano_de_contas, validar_lancamento, registrar_lancamento,
                ajustar_plano, encerrar_sem_lancamento]

    def executar(self, nome: str, argumentos: dict) -> tuple[bool, str]:
        """Executa uma ferramenta pedida pelo modelo. Nunca levanta exceção para o loop."""
        por_nome = {f.name: f for f in self.ferramentas()}
        if nome not in por_nome:
            return False, f"Ferramenta inexistente: {nome}. Disponíveis: {', '.join(por_nome)}."
        if self.falhas_simuladas.get(nome, 0) > 0:
            self.falhas_simuladas[nome] -= 1
            return False, f"Erro temporário em {nome}: serviço indisponível (falha simulada). Nada foi gravado. Tente novamente."
        try:
            return True, str(por_nome[nome].invoke(argumentos))
        except (FalhaDeFerramenta, ValidationError, ValueError, TypeError, ArithmeticError) as e:
            return False, f"Erro em {nome}: {e}"
        except OSError as e:
            return False, f"Erro de gravação em {nome}: {e.strerror}"

    def _gravar(self, lanc: Lancamento) -> dict:
        agora = datetime.now().astimezone()
        registro = {
            "id": agora.strftime("L%Y%m%d%H%M%S%f"),
            "registrado_em": agora.isoformat(timespec="seconds"),
            "operacao": self.operacao,
            "partidas": [
                {"tipo": p.tipo, "conta": p.conta, "nome": plano_contas.PLANO_DE_CONTAS[p.conta][0],
                 "valor": f"{p.valor:.2f}"} for p in lanc.partidas],
            "historico": lanc.historico,
            "justificativa": lanc.justificativa,
            "situacao": "pendente de conferência humana",
        }
        self.arquivo_diario.parent.mkdir(parents=True, exist_ok=True)
        with self.arquivo_diario.open("a", encoding="utf-8") as f:
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")
        return registro
