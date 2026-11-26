"""Quanto custaria a tarifa zero (Caio, 26/11/2026: *"há uma discussão sobre deixar os ônibus
ou trens gratuitos de finais de semana, ou todos os dias [...] é possível medir esse custo?"*
e *"coloque oq dá pra mostrar, o resto deixe nos propostas"*).

A conta é a de primeira ordem: de graça, o governo paga o que já paga mais o que o passageiro
paga hoje. Quanto mais gente andaria, e quantos ônibus a mais isso pede, fica de fora: seria
previsão. Tudo vem de `relatorios.py` (lido à mão, com prazo em `leituras.py`): os ônibus da
cidade de São Paulo (SPTrans e prefeitura), o Metrô e a CPTM (balanços no Diário Oficial) e as
cidades que já têm ônibus de graça (Siconfi). Mora em Impostos › Isenções e subsídios e
responde à pergunta "Quanto custaria o ônibus de graça?".
"""

from __future__ import annotations

from datetime import date

from sacibras import relatorios
from sacibras.relatorios import CidadeTarifaZero
from sacibras.schema import Cartao, Grafico, LinhaTabela, Tabela
from sacibras.secoes.base import Contexto, br, grafico, serie
from sacibras.tipos import Ponto

Pecas = tuple[list[Cartao], list[Grafico], list[Tabela], str]


def metro_passageiro(ano: int) -> float:
    """O que o passageiro pagou ao Metrô (R$ mi): a receita tarifária sem o que o estado paga
    pelas linhas concedidas e sem o crédito vendido e não usado."""
    m = relatorios.TARIFA_METRO[ano]
    return m.tarifaria - m.apoio_ppp - m.breakage


def metro_estado(ano: int) -> float:
    m = relatorios.TARIFA_METRO[ano]
    return m.apoio_ppp + m.gratuidades


def cptm_passageiro(ano: int) -> float:
    c = relatorios.TARIFA_CPTM[ano]
    return c.transporte - c.recomposicao


def cptm_estado(ano: int) -> float:
    c = relatorios.TARIFA_CPTM[ano]
    return c.recomposicao + c.subvencao + c.gratuidades


def _anual(valores: dict[int, float]) -> list[Ponto]:
    return [(date(a, 1, 1), v) for a, v in sorted(valores.items())]


def _onibus() -> Grafico:
    dados = relatorios.TARIFA_SP_ONIBUS
    passagem = {a: d.passagem for a, d in dados.items()}
    subsidio = {a: d.subsidio for a, d in dados.items()}
    return grafico(
        "tarifa-sp",
        "Quem paga o ônibus em São Paulo",
        [
            serie("passagem", "Passagem", _anual(passagem), casas=2),
            serie("subsidio", "Prefeitura", _anual(subsidio), casas=2),
        ],
        tipo="empilhado",
        unidade="R$ bi",
        casas=1,
        periodicidade="A",
        fonte=relatorios.FONTE_TARIFA_SP_ONIBUS,
        nota=(
            "Ônibus municipais, em caixa. Com tarifa zero, a prefeitura pagaria a soma, antes "
            "dos passageiros novos."
        ),
    )


def _trilhos() -> Grafico:
    anos = sorted(relatorios.TARIFA_METRO)
    passageiro = {a: (metro_passageiro(a) + cptm_passageiro(a)) / 1000 for a in anos}
    estado = {a: (metro_estado(a) + cptm_estado(a)) / 1000 for a in anos}
    return grafico(
        "tarifa-trilhos",
        "Quem paga o Metrô e a CPTM",
        [
            serie("passageiro", "Passagem", _anual(passageiro), casas=2),
            serie("estado", "Estado", _anual(estado), casas=2),
        ],
        tipo="empilhado",
        unidade="R$ bi",
        casas=1,
        periodicidade="A",
        fonte=f"{relatorios.FONTE_TARIFA_TRILHOS} (cálculo próprio)",
        nota=(
            "O estado paga as gratuidades, a subvenção e a parte da tarifa das linhas "
            "concedidas; obra fica de fora. Sem a passagem das linhas concedidas, que não é "
            "publicada."
        ),
    )


def _hoje_e_de_graca() -> Tabela:
    ultimo = max(relatorios.TARIFA_SP_ONIBUS)
    ano = max(relatorios.TARIFA_METRO)
    onibus = relatorios.TARIFA_SP_ONIBUS[ultimo]
    linhas: list[tuple[str, float, float, float | None]] = [
        (
            "Ônibus da prefeitura",
            onibus.passagem,
            onibus.subsidio,
            onibus.passagem * relatorios.TARIFA_SP_SABADO,
        ),
        (
            "Metrô",
            metro_passageiro(ano) / 1000,
            metro_estado(ano) / 1000,
            metro_passageiro(ano) / 1000 * relatorios.TARIFA_METRO_FIM_DE_SEMANA,
        ),
        ("CPTM", cptm_passageiro(ano) / 1000, cptm_estado(ano) / 1000, None),
    ]
    soma = ("Os três", sum(x[1] for x in linhas), sum(x[2] for x in linhas), None)
    return Tabela(
        id="tarifa-zero-sp",
        titulo="Hoje e de graça, em São Paulo",
        subtitulo=f"R$ bi por ano, {ultimo}",
        colunas=["Passageiro paga", "Governo paga", "De graça todo dia", "Só no fim de semana"],
        linhas=[
            LinhaTabela(
                rotulo=nome,
                valores=[round(p, 2), round(g, 2), round(p + g, 2), _2(fds)],
                unidade="",
                casas=2,
            )
            for nome, p, g, fds in [*linhas, soma]
        ],
        fonte=(
            f"{relatorios.FONTE_TARIFA_SP_ONIBUS}; {relatorios.FONTE_TARIFA_TRILHOS} "
            "(cálculo próprio)"
        ),
        nota=(
            "De graça = o que o governo já paga mais a passagem, sem os passageiros novos; no "
            "ônibus, o fim de semana é só o sábado (o domingo já é de graça). Sem as linhas "
            "concedidas e os ônibus da EMTU, que não publicam a passagem."
        ),
    )


def _2(x: float | None) -> float | None:
    return None if x is None else round(x, 2)


def _quem_paga() -> Tabela:
    mes = relatorios.TARIFA_SP_QUEM_PAGA_MES
    return Tabela(
        id="tarifa-sp-quem-paga",
        titulo="Quem paga o ônibus em São Paulo",
        subtitulo="parte do custo, projeção para 2026",
        colunas=["% do custo", "R$ bi por ano"],
        linhas=[
            LinhaTabela(
                rotulo=quem,
                valores=[round(pct, 1), round(pct / 100 * mes * 12 / 1000, 1)],
                unidade="",
                casas=1,
            )
            for quem, pct in relatorios.TARIFA_SP_QUEM_PAGA.items()
        ],
        fonte=relatorios.FONTE_TARIFA_SP_PLANILHA,
        nota="O empregador paga a parte dele no vale-transporte; de graça, ela deixa de entrar.",
    )


def _por_habitante(c: CidadeTarifaZero) -> list[str]:
    """Em texto: a tabela tem uma casa por linha, e o gasto por habitante não leva vírgula."""
    return [
        br(c.gasto, 1),
        br(c.gasto * 1e6 / c.populacao, 0),
        br(c.gasto / c.receita * 100, 1),
    ]


def _cidades() -> Tabela:
    cidades = sorted(relatorios.TARIFA_ZERO_CIDADES, key=lambda c: -c.gasto / c.receita)
    sp = relatorios.TARIFA_SP_2024
    de_graca = CidadeTarifaZero(
        "São Paulo (SP), se fosse de graça",
        "",
        sp.gasto + relatorios.TARIFA_SP_ONIBUS[2024].passagem * 1000,
        sp.populacao,
        sp.receita,
    )
    return Tabela(
        id="tarifa-zero-cidades",
        titulo="O ônibus de graça nas cidades",
        subtitulo="gasto da prefeitura com o ônibus, 2024",
        colunas=["R$ mi", "R$ por habitante", "% da receita corrente"],
        linhas=[
            LinhaTabela(
                rotulo=f"{c.cidade}, desde {c.desde}",
                valores=[],
                textos=_por_habitante(c),
                unidade="",
                casas=1,
                grupo="De graça todo dia",
            )
            for c in cidades
        ]
        + [
            LinhaTabela(
                rotulo=c.cidade,
                valores=[],
                textos=_por_habitante(c),
                unidade="",
                grupo="São Paulo",
            )
            for c in (sp, de_graca)
        ],
        fonte=f"{relatorios.FONTE_TARIFA_ZERO_CIDADES}; {relatorios.FONTE_TARIFA_SP_ONIBUS}",
        nota=(
            "Receita corrente sem a parte do FUNDEB. Em São Paulo, de graça soma a passagem "
            "ao subsídio, sem os passageiros novos (cálculo próprio)."
        ),
    )


def pecas(ctx: Contexto) -> Pecas:
    del ctx  # tudo vem do que foi lido à mão
    tabelas = [_hoje_e_de_graca(), _quem_paga(), _cidades()]
    return [], [_onibus(), _trilhos()], tabelas, ""
