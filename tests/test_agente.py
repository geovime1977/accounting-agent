from decimal import Decimal

import pytest
from langchain_core.messages import AIMessage

from accounting_agent.agents.executor import executar
from accounting_agent.config import Config
from accounting_agent.modelos import Lancamento, Plano
from accounting_agent.registro import Registro
from accounting_agent.tools.caixa import Caixa
from accounting_agent.tools.plano_contas import consultar
from accounting_agent.tools.validacao import validar, valores_no_texto

OP = "Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária."


def args(valor="2500.00", debito="4.1.2", credito="1.1.2", valor_credito=None, etapa=3):
    return {"etapa": etapa, "historico": "Pagamento de aluguel, competência 11/2026",
            "justificativa": "Despesa aumenta no débito e banco reduz no crédito.",
            "partidas": [{"conta": debito, "tipo": "debito", "valor": valor},
                         {"conta": credito, "tipo": "credito", "valor": valor_credito or valor}]}


def lanc(**k):
    a = args(**k)
    a.pop("etapa")
    return Lancamento.model_validate(a)


def chamada(nome, argumentos, i):
    return AIMessage("", tool_calls=[{"name": nome, "args": argumentos, "id": f"c{i}"}])


class LLMRoteirizado:
    """Substitui só o modelo, para testar o loop sem rede."""

    def __init__(self, respostas, plano=None):
        self.respostas, self.vistas = list(respostas), []
        self.plano = plano or Plano.model_validate({"objetivo": "Lançar", "etapas": [
            {"numero": 9, "descricao": "Consultar", "ferramenta": "consultar_plano_de_contas", "motivo": "base"},
            {"numero": 9, "descricao": "Registrar", "ferramenta": "registrar_lancamento", "motivo": "fim"}]})

    def with_structured_output(self, *_, **__):
        llm = self
        return type("P", (), {"invoke": lambda s, m: {"parsed": llm.plano, "raw": None, "parsing_error": None}})()

    def bind_tools(self, _):
        return self

    def invoke(self, mensagens):
        self.vistas.append(list(mensagens))
        r = self.respostas.pop(0) if len(self.respostas) > 1 else self.respostas[0]
        if isinstance(r, Exception):
            raise r
        return r


@pytest.fixture
def rodar(tmp_path):
    def _rodar(respostas, op=OP, falhas=None, maximo=8):
        caixa = Caixa(op, tmp_path / "diario.jsonl", falhas or {})
        llm = LLMRoteirizado(respostas)
        return executar(op, llm, Config("teste", maximo), Registro(silencioso=True), caixa), caixa, llm
    return _rodar


CONSULTA = chamada("consultar_plano_de_contas", {"etapa": 1}, 1)
VALIDA = chamada("validar_lancamento", args(), 2)
FIM = AIMessage("Lançamento registrado.")


@pytest.mark.parametrize("texto,esperado", [
    ("R$ 2.500,00", ["2500.00"]), ("r$480", ["480"]), ("R$ 1.200,5 e R$ 30,00", ["1200.5", "30.00"]),
    ("R$ 1.234.567,89", ["1234567.89"]), ("R$ 2500,00", ["2500.00"]), ("sem valor", [])])
def test_valores(texto, esperado):
    assert valores_no_texto(texto) == [Decimal(v) for v in esperado]


def test_consulta_ignora_acento_e_caixa():
    assert [c["codigo"] for c in consultar("SERVICOS")] == ["3.1.1"]
    assert len(consultar()) == 7 and len(consultar(grupo="ativo")) == 3


def test_lancamento_valido():
    assert validar(lanc(), OP) == []


@pytest.mark.parametrize("k,trecho", [
    ({"valor_credito": "2400.00"}, "diferentes"), ({"debito": "9.9.9"}, "não existe"),
    ({"valor": "9999.00"}, "não aparece"), ({"valor": "-2500.00"}, "Valor inválido"),
    ({"debito": "1.1.2"}, "ao mesmo tempo"), ({"valor": "2500.001"}, "duas casas")])
def test_lancamento_invalido(k, trecho):
    assert any(trecho in e for e in validar(lanc(**k), OP))


def test_operacao_sem_valor_e_recusada():
    assert any("não informa valor" in e for e in validar(lanc(), "Paguei o aluguel."))


def test_valor_infinito_nao_passa():
    assert validar(Lancamento.model_construct(
        partidas=[], historico="x" * 20, justificativa="y" * 20), OP)


def test_fluxo_feliz(rodar):
    r, caixa, llm = rodar([CONSULTA, chamada("validar_lancamento", args(), 2),
                           chamada("registrar_lancamento", args(), 3), FIM])
    assert r.status == "registrado" and r.lancamento["partidas"][0]["conta"] == "4.1.2"
    assert caixa.arquivo_diario.read_text().count("\n") == 1
    assert [e.numero for e in r.plano] == [1, 2]
    assert "4.1.2" not in str(llm.vistas[0])  # plano de contas fora do prompt


def test_falha_temporaria_e_recuperada(rodar):
    r, *_ = rodar([CONSULTA, CONSULTA, VALIDA, chamada("registrar_lancamento", args(), 3), FIM],
                  falhas={"consultar_plano_de_contas": 1})
    assert r.status == "registrado" and r.chamadas.count("consultar_plano_de_contas") == 2


def test_dado_invalido_volta_ao_modelo(rodar):
    r, _, llm = rodar([CONSULTA, chamada("registrar_lancamento", args(valor_credito="1.00"), 2), VALIDA,
                       chamada("registrar_lancamento", args(), 3), FIM])
    assert r.status == "registrado"
    assert "Lançamento recusado" in llm.vistas[2][-1].content and llm.vistas[2][-1].status == "error"


def test_nao_registra_sem_consultar_nem_duas_vezes(rodar):
    reg = chamada("registrar_lancamento", args(), 2)
    r, caixa, _ = rodar([reg, CONSULTA, VALIDA, reg, reg, FIM])
    assert r.status == "registrado" and caixa.arquivo_diario.read_text().count("\n") == 1


def test_falhas_seguidas_encerram(rodar):
    r, caixa, _ = rodar([chamada("ferramenta_inventada", {}, 1)])
    assert r.status == "falhas_seguidas" and r.iteracoes == 3 and not caixa.arquivo_diario.exists()


def test_limite_de_iteracoes(rodar):
    r, *_ = rodar([CONSULTA], maximo=4)
    assert r.status == "limite_de_iteracoes" and r.iteracoes == 4 and r.lancamento is None


def test_texto_sem_ferramenta_nao_vira_lancamento(rodar):
    r, *_ = rodar([AIMessage("Débito aluguel, crédito bancos. Pronto!")])
    assert r.status == "falhas_seguidas" and r.lancamento is None


def test_encerrar_sem_lancamento(rodar):
    r, *_ = rodar([chamada("encerrar_sem_lancamento", {"motivo": "sem valor"}, 1)], op="Paguei o aluguel.")
    assert r.status == "encerrado_sem_lancamento" and r.lancamento is None


def test_erro_do_modelo_nao_trava(rodar):
    r, *_ = rodar([RuntimeError("rede")])
    assert r.status == "erro"


def test_replanejamento(rodar):
    novo = [{"numero": 1, "descricao": "Outra", "ferramenta": "nenhuma", "motivo": "falhou"}]
    r, *_ = rodar([chamada("ajustar_plano", {"motivo": "falha", "etapas": novo}, 1), CONSULTA, VALIDA,
                   chamada("registrar_lancamento", args(), 3), FIM])
    assert r.status == "registrado" and r.plano[0].descricao == "Outra"


def test_registrar_exige_validacao_das_mesmas_partidas(rodar):
    reg = chamada("registrar_lancamento", args(), 3)
    outra = chamada("validar_lancamento", args(credito="1.1.1"), 2)
    r, _, llm = rodar([CONSULTA, outra, reg, VALIDA, reg, FIM])
    assert r.status == "registrado" and "Valide estas mesmas partidas" in llm.vistas[3][-1].content


def test_andamento_percorre_o_plano(rodar):
    r, *_ = rodar([CONSULTA, VALIDA, chamada("registrar_lancamento", args(), 3), FIM])
    assert r.etapas_pendentes == []
    r, *_ = rodar([chamada("encerrar_sem_lancamento", {"motivo": "sem valor"}, 1)], op="Paguei o aluguel.")
    assert r.etapas_pendentes == [1, 2]


def test_validacao_negativa_nao_conclui_etapa():
    from accounting_agent.agents.andamento import Andamento
    from accounting_agent.modelos import Etapa
    a = Andamento([Etapa(numero=1, descricao="v", ferramenta="validar_lancamento", motivo="m")])
    assert "falhou" in a.marcar("validar_lancamento", False) and a.pendentes == [1]
    assert "concluída" in a.marcar("validar_lancamento", True) and a.pendentes == []


def test_replanejar_nao_zera_falhas(rodar):
    novo = [{"numero": 1, "descricao": "x", "ferramenta": "nenhuma", "motivo": "m"}]
    ruim, aj = chamada("ferramenta_inventada", {}, 1), chamada("ajustar_plano", {"motivo": "f", "etapas": novo}, 2)
    r, *_ = rodar([ruim, aj, ruim, aj, ruim, aj])
    assert r.status == "falhas_seguidas" and r.iteracoes == 5
