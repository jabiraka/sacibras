"""Quanto de imposto cada décimo de renda paga: a conta, família a família, da POF.

Método de incidência estática (o do Commitment to Equity, CEQ), em quatro blocos:

- **Consumo**: o gasto da família em cada grupo da POF vezes a alíquota média dos produtos do
  grupo na Tabela de Recursos e Usos do IBGE (`dados/pof_tru.py`). A alíquota já é a parte do
  imposto no preço pago, então imposto = gasto × alíquota.
- **Renda e previdência**: o IR e a previdência que a pessoa diz ter descontados do salário, do
  13º, da aposentadoria; o complemento do IR na declaração; o INSS pago por conta própria e o
  DAS do MEI.
- **INSS do patrão**: 20 % do salário de quem é empregado do setor privado e tem desconto de
  INSS (Lei 8.212/1991, art. 22, I; ver `leis.INSS_PATRONAL`). Hipótese central do CEQ: quem
  arca é o trabalhador, e a contribuição entra também na renda dele. Empresa do Simples paga
  menos, e por isso a faixa vai de zero a 20 %.
- **Patrimônio**: IPTU, ITR, IPVA e IOF que a família declara.

A ordem é a renda bruta por pessoa (a `RENDA_TOTAL` da POF, monetária e não monetária, dividida
pelos moradores) e cada décimo tem 10 % das pessoas. O peso de cada bloco é a soma do imposto
do décimo dividida pela soma da renda do décimo (ou do gasto de consumo, na outra medida).

A faixa junta duas dúvidas: a da amostra (90 %, pelos 200 pesos de replicação da POF
2024-2025) e a de quem paga o INSS do patrão (de zero a 20 %).

Nada aqui é ajustado à arrecadação: a POF capta menos renda e menos imposto do que existe, e
escalar só o imposto exageraria o peso. A conferência contra a arrecadação (`conferir`) diz
quanto a POF capta de cada bloco.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from sacibras import leis
from sacibras.dados.pof_tru import GRUPOS, aliquota_do_grupo
from sacibras.fontes import ibge_pof, ibge_tru, ocde_receita
from sacibras.fontes.ibge_pof import Familia
from sacibras.fontes.ibge_tru import ULTIMO_12, ULTIMO_68

BLOCOS = ("consumo", "renda", "patronal", "patrimonio")
NOMES = {
    "consumo": "Consumo",
    "renda": "Renda e previdência",
    "patronal": "INSS do patrão",
    "patrimonio": "Patrimônio",
}
DECIMOS = 10

TRANSFERENCIAS = ("aposentadoria", "assistencia", "auxilios")
"""O que a família recebe do governo em dinheiro (ver `ibge_pof.APOSENTADORIA` e as outras)."""
NOMES_RECEBE = {
    "aposentadoria": "Aposentadoria e pensão",
    "assistencia": "Bolsa Família, BPC e outros",
    "auxilios": "Seguro-desemprego e auxílios",
}
FAIXAS_SM = ((0.0, 0.5), (0.5, 1.0), (1.0, 2.0), (2.0, 3.0), (3.0, 5.0), (5.0, 10.0), (10.0, None))
"""Faixas de renda por pessoa, em salários mínimos do mês de referência da POF."""
SALARIO_MINIMO_DA_POF = {2024: 1518.0, 2017: 954.0}
"""R$ do mês a que o IBGE leva os valores (jan/2025 e jan/2018). O IBGE usa os mesmos nas
classes de rendimento das tabelas publicadas (POF 2024-2025, tabela 2.1.1: "Até R$ 3036", dois
mínimos), lidas em 09/12/2026."""


@dataclass
class Decimo:
    numero: int
    pessoas: float
    renda_por_pessoa: float
    """R$ por mês, a renda bruta observada (sem o INSS do patrão)."""
    em_renda: dict[str, float]
    """{bloco: % da renda bruta (com o INSS do patrão, quando ele entra)}."""
    em_gasto: dict[str, float]
    """{bloco: % do gasto de consumo}."""
    bi_ano: dict[str, float] = field(default_factory=dict)
    """{bloco: R$ bi por ano}, o que a POF capta do décimo (a preços da POF)."""
    recebe: dict[str, float] = field(default_factory=dict)
    """{transferência: % da renda bruta}, o que o décimo recebe do governo."""
    recebe_bi: dict[str, float] = field(default_factory=dict)
    """{transferência: R$ bi por ano}."""
    contribuicao: float = 0.0
    """% da renda: a previdência do trabalhador e a do patrão, para a conta em que a
    previdência é poupança (sai do imposto junto com a aposentadoria)."""
    pessoas_pct: float = 0.0
    """% da população no grupo (10 nos décimos)."""

    @property
    def total_recebe(self) -> float:
        return sum(self.recebe.values())

    @property
    def liquido(self) -> float:
        """Imposto menos o que recebe, em % da renda: positivo, paga mais do que recebe."""
        return self.total - self.total_recebe

    @property
    def liquido_sem_previdencia(self) -> float:
        """O mesmo, com a previdência fora dos dois lados (contribuição e aposentadoria)."""
        return self.total - self.contribuicao - self.total_recebe + self.recebe["aposentadoria"]

    @property
    def liquido_bi(self) -> float:
        return self.total_bi - sum(self.recebe_bi.values())

    @property
    def total(self) -> float:
        return sum(self.em_renda.values())

    @property
    def total_gasto(self) -> float:
        return sum(self.em_gasto.values())

    @property
    def total_bi(self) -> float:
        return sum(self.bi_ano.values())


def aliquotas_dos_grupos(
    aliquotas: dict[str, float], familias_tru: dict[str, float]
) -> dict[str, float]:
    """{grupo da POF: alíquota em %}."""
    return {
        g: aliquota_do_grupo(produtos, aliquotas, familias_tru)
        for g, (_, produtos) in GRUPOS.items()
    }


def impostos(f: Familia, aliquotas: dict[str, float], patronal: float) -> dict[str, float]:
    """{bloco: R$ por mês} de uma família. `patronal` em fração do salário (0,2 = 20 %)."""
    consumo = sum(v * aliquotas.get(g, 0.0) / 100 for g, v in f.consumo.items())
    return {
        "consumo": consumo,
        "renda": f.ir + f.previdencia + f.outros_descontos + f.iss,
        "patronal": patronal * f.salario_privado_com_inss,
        "patrimonio": f.patrimonio + f.iof,
    }


def decimos(
    familias: Sequence[Familia],
    aliquotas: dict[str, float],
    patronal: float = 0.20,
    peso: Callable[[Familia], float] | None = None,
) -> list[Decimo]:
    """Os dez décimos de pessoas pela renda bruta por pessoa. `peso` troca o peso final pelo de
    uma réplica."""
    peso_de = peso or (lambda f: f.peso)
    validas = [f for f in familias if f.moradores > 0 and peso_de(f) > 0]
    validas.sort(key=lambda f: f.renda / f.moradores)
    total = sum(peso_de(f) * f.moradores for f in validas)
    grupos: list[int] = []
    acumulado = 0.0
    for f in validas:
        meio = acumulado + peso_de(f) * f.moradores / 2
        acumulado += peso_de(f) * f.moradores
        grupos.append(min(int(meio / total * DECIMOS), DECIMOS - 1))
    return _somar(validas, grupos, DECIMOS, aliquotas, patronal, peso_de)


def por_salario_minimo(
    familias: Sequence[Familia],
    aliquotas: dict[str, float],
    salario_minimo: float,
    patronal: float = 0.20,
) -> list[Decimo]:
    """Um grupo por faixa de `FAIXAS_SM` (renda bruta por pessoa em salários mínimos). O
    `numero` é a ordem da faixa, de 1."""
    validas = [f for f in familias if f.moradores > 0 and f.peso > 0]
    grupos = []
    for f in validas:
        sm = f.renda / f.moradores / salario_minimo
        grupos.append(next(i for i, (_, ate) in enumerate(FAIXAS_SM) if ate is None or sm < ate))
    return _somar(validas, grupos, len(FAIXAS_SM), aliquotas, patronal, lambda f: f.peso)


def _somar(
    familias: Sequence[Familia],
    grupos: Sequence[int],
    n: int,
    aliquotas: dict[str, float],
    patronal: float,
    peso_de: Callable[[Familia], float],
) -> list[Decimo]:
    chaves = ("_pessoas", "_renda", "_renda_obs", "_gasto", "_contribuicao")
    somas = [dict.fromkeys((*chaves, *BLOCOS, *TRANSFERENCIAS), 0.0) for _ in range(n)]
    for f, d in zip(familias, grupos, strict=True):
        w = peso_de(f)
        s = somas[d]
        imp = impostos(f, aliquotas, patronal)
        s["_pessoas"] += w * f.moradores
        s["_renda_obs"] += w * f.renda
        s["_renda"] += w * (f.renda + imp["patronal"])
        s["_gasto"] += w * sum(f.consumo.values())
        s["_contribuicao"] += w * (f.previdencia + imp["patronal"])
        for b in BLOCOS:
            s[b] += w * imp[b]
        for t in TRANSFERENCIAS:
            s[t] += w * getattr(f, t)
    pessoas = sum(s["_pessoas"] for s in somas)
    saida = []
    for i, s in enumerate(somas, start=1):
        renda = s["_renda"]

        def pct(v: float, base: float = renda) -> float:
            return v / base * 100 if base else 0.0

        saida.append(
            Decimo(
                i,
                s["_pessoas"],
                s["_renda_obs"] / s["_pessoas"] if s["_pessoas"] else 0.0,
                {b: pct(s[b]) for b in BLOCOS},
                {b: pct(s[b], s["_gasto"]) for b in BLOCOS},
                {b: s[b] * 12 / 1e9 for b in BLOCOS},
                {t: pct(s[t]) for t in TRANSFERENCIAS},
                {t: s[t] * 12 / 1e9 for t in TRANSFERENCIAS},
                pct(s["_contribuicao"]),
                s["_pessoas"] / pessoas * 100 if pessoas else 0.0,
            )
        )
    return saida


def percentil(valores: list[float], p: float) -> float:
    """Percentil por interpolação linear (p de 0 a 100)."""
    ordem = sorted(valores)
    if not ordem:
        return 0.0
    pos = (len(ordem) - 1) * p / 100
    baixo = int(pos)
    alto = min(baixo + 1, len(ordem) - 1)
    return ordem[baixo] + (ordem[alto] - ordem[baixo]) * (pos - baixo)


def _replica(r: int) -> Callable[[Familia], float]:
    def peso(f: Familia) -> float:
        return f.replicas[r]

    return peso


@dataclass
class Faixa:
    inferior: list[float]
    superior: list[float]
    """% da renda, por décimo."""
    inferior_gasto: list[float]
    superior_gasto: list[float]
    inferior_bi: list[float] = field(default_factory=list)
    superior_bi: list[float] = field(default_factory=list)
    """R$ bi por ano, por décimo."""
    inferior_liquido: list[float] = field(default_factory=list)
    superior_liquido: list[float] = field(default_factory=list)
    """Imposto menos o que recebe, % da renda, por décimo."""
    inferior_liquido_bi: list[float] = field(default_factory=list)
    superior_liquido_bi: list[float] = field(default_factory=list)


def faixa(
    familias: Sequence[Familia], aliquotas: dict[str, float], patronal: float = 0.20
) -> Faixa:
    """Do menor ao maior total de cada décimo entre: as réplicas (5 % e 95 %), com o INSS do
    patrão; e a conta sem ele. Sem réplicas, só a segunda dúvida."""
    sem = decimos(familias, aliquotas, 0.0)
    central = decimos(familias, aliquotas, patronal)
    n = min((len(f.replicas) for f in familias), default=0)
    por_replica: list[list[Decimo]] = []
    for r in range(n):
        por_replica.append(decimos(familias, aliquotas, patronal, peso=_replica(r)))
    medidas: list[Callable[[Decimo], float]] = [
        lambda x: x.total,
        lambda x: x.total_gasto,
        lambda x: x.total_bi,
        lambda x: x.liquido,
        lambda x: x.liquido_bi,
    ]
    pontas: list[tuple[list[float], list[float]]] = [([], []) for _ in medidas]
    for d in range(DECIMOS):
        for medida, (inf, sup) in zip(medidas, pontas, strict=True):
            valores = [medida(central[d]), medida(sem[d])]
            if por_replica:
                replicas = [medida(x[d]) for x in por_replica]
                valores += [percentil(replicas, 5), percentil(replicas, 95)]
            inf.append(min(valores))
            sup.append(max(valores))
    return Faixa(*(lista for par in pontas for lista in par))


def anual_bi(familias: Sequence[Familia], aliquotas: dict[str, float]) -> dict[str, float]:
    """O que a POF capta de cada bloco, em R$ bi por ano (para conferir com a arrecadação)."""
    soma = dict.fromkeys(BLOCOS, 0.0)
    renda = 0.0
    for f in familias:
        imp = impostos(f, aliquotas, 0.20)
        for b in BLOCOS:
            soma[b] += f.peso * imp[b]
        renda += f.peso * f.renda
    saida = {b: v * 12 / 1e9 for b, v in soma.items()}
    saida["renda_das_familias"] = renda * 12 / 1e9
    return saida


# ---------------------------------------------------------------------- o comando `sacibras pof`

ARQUIVO = Path(__file__).resolve().parents[1] / "dados" / "incidencia.json"
TRU_DA_POF = {2024: (ULTIMO_68, ULTIMO_12), 2017: (2018, None)}
"""A TRU de cada POF: a de 2024-2025 usa o nível 68 de 2021 levado a 2023 pelo nível 12; a de
2017-2018, o nível 68 de 2018."""
ARRECADACAO_DA_POF = {2024: 2024, 2017: 2018}
"""O ano da arrecadação (OCDE) contra o qual se confere o que a POF capta."""


def aliquotas_da_pof(ano: int) -> tuple[dict[str, float], dict[str, float], str]:
    """({grupo da POF: % de imposto no preço}, {produto: %}, descrição da TRU usada)."""
    base_ano, novo_ano = TRU_DA_POF[ano]
    produtos = ibge_tru.nivel_68(base_ano)
    diretas = ibge_tru.aliquotas(produtos)
    descricao = f"nível 68 de {base_ano}"
    if novo_ano:
        diretas, _ = ibge_tru.levar_a(produtos, ibge_tru.nivel_12(novo_ano))
        descricao += f", levado a {novo_ano} pelo nível 12"
    totais = ibge_tru.com_insumos(produtos, diretas, ibge_tru.matrizes_68(base_ano))
    familias_tru = {c: p.familias for c, p in produtos.items()}
    return aliquotas_dos_grupos(totais, familias_tru), totais, descricao


def conferir(
    familias: Sequence[Familia],
    grupos: dict[str, float],
    por_produto: dict[str, float],
    ano_da_tru: int,
    ano: int,
) -> dict[str, dict[str, float]]:
    """{bloco: {pof, arrecadado, capta}} em R$ bi por ano. O consumo das famílias no imposto
    sobre bens e serviços sai da própria TRU (a parte que vai ao consumo das famílias)."""
    pof = anual_bi(familias, grupos)
    produtos = ibge_tru.nivel_68(ano_da_tru)
    das_familias = sum(por_produto[c] / 100 * p.familias for c, p in produtos.items())
    parte = das_familias / sum(p.impostos for p in produtos.values())
    ocde = ocde_receita.carga(
        ["BRA"],
        ["S13"],
        ["T_1100", "T_2100", "T_2200", "T_4100", "T_5100", "T_5200"],
        inicio=ano,
        unidade="XDC",
    )

    def de(codigo: str) -> float:
        return ocde.get(("BRA", "S13", codigo), {}).get(ano, 0.0)

    arrecadado = {
        "consumo": de("T_5100") * parte,
        "renda": de("T_1100") + de("T_2100"),
        "patronal": de("T_2200"),
        "patrimonio": de("T_4100") + de("T_5200"),
    }
    return {
        b: {
            "pof": round(pof[b], 1),
            "arrecadado": round(arrecadado[b], 1),
            "capta": round(pof[b] / arrecadado[b] * 100, 1) if arrecadado[b] else 0.0,
        }
        for b in BLOCOS
    }


def gerar(pasta: Path, anos: Sequence[int] = (2024, 2017)) -> dict[str, object]:
    """Lê cada POF, faz a conta e devolve o que vai para `dados/incidencia.json`."""
    edicoes: list[dict[str, object]] = []
    for ano in anos:
        edicao = ibge_pof.EDICOES[ano]
        aberta = ibge_pof.preparar(edicao, pasta)
        familias = list(ibge_pof.ler(edicao, aberta).values())
        grupos, por_produto, tru = aliquotas_da_pof(ano)
        patronal = leis.INSS_PATRONAL / 100
        central = decimos(familias, grupos, patronal)
        fx = faixa(familias, grupos, patronal)
        sem = decimos(familias, grupos, 0.0)
        sm = SALARIO_MINIMO_DA_POF[ano]
        faixas_sm = por_salario_minimo(familias, grupos, sm, patronal)
        edicoes.append(
            {
                "ano": ano,
                "nome": edicao.nome,
                "tru": tru,
                "replicas": edicao.replicas,
                "decimos": [
                    {
                        "decimo": d.numero,
                        "renda_por_pessoa": round(d.renda_por_pessoa),
                        "em_renda": {b: round(v, 2) for b, v in d.em_renda.items()},
                        "em_gasto": {b: round(v, 2) for b, v in d.em_gasto.items()},
                        "pessoas_mi": round(d.pessoas / 1e6, 2),
                        "bi_ano": {b: round(v, 1) for b, v in d.bi_ano.items()},
                        "total_sem_patronal": round(s.total, 2),
                        "faixa": [round(fx.inferior[i], 2), round(fx.superior[i], 2)],
                        "faixa_bi": [round(fx.inferior_bi[i], 1), round(fx.superior_bi[i], 1)],
                        "faixa_gasto": [
                            round(fx.inferior_gasto[i], 2),
                            round(fx.superior_gasto[i], 2),
                        ],
                        **_recebe(d),
                        "faixa_liquido": [
                            round(fx.inferior_liquido[i], 2),
                            round(fx.superior_liquido[i], 2),
                        ],
                        "faixa_liquido_bi": [
                            round(fx.inferior_liquido_bi[i], 1),
                            round(fx.superior_liquido_bi[i], 1),
                        ],
                    }
                    for i, (d, s) in enumerate(zip(central, sem, strict=True))
                ],
                "salario_minimo": sm,
                "faixas_sm": [
                    {
                        "de": de,
                        "ate": ate,
                        "pessoas_pct": round(d.pessoas_pct, 2),
                        "pessoas_mi": round(d.pessoas / 1e6, 2),
                        "renda_por_pessoa": round(d.renda_por_pessoa),
                        "em_renda": {b: round(v, 2) for b, v in d.em_renda.items()},
                        "bi_ano": {b: round(v, 1) for b, v in d.bi_ano.items()},
                        **_recebe(d),
                    }
                    for (de, ate), d in zip(FAIXAS_SM, faixas_sm, strict=True)
                ],
                "conferencia": conferir(
                    familias, grupos, por_produto, TRU_DA_POF[ano][0], ARRECADACAO_DA_POF[ano]
                ),
                "aliquotas": {g: round(v, 2) for g, v in sorted(grupos.items())},
            }
        )
    return {"gerado_em": date.today().isoformat(), "edicoes": edicoes}


def _recebe(d: Decimo) -> dict[str, object]:
    """O que o grupo recebe e o líquido, para o JSON."""
    return {
        "recebe": {t: round(v, 2) for t, v in d.recebe.items()},
        "recebe_bi": {t: round(v, 1) for t, v in d.recebe_bi.items()},
        "contribuicao": round(d.contribuicao, 2),
        "liquido": round(d.liquido, 2),
        "liquido_sem_previdencia": round(d.liquido_sem_previdencia, 2),
        "liquido_bi": round(d.liquido_bi, 1),
    }


def gravar(dados: dict[str, object], arquivo: Path = ARQUIVO) -> Path:
    arquivo.write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n", "utf-8")
    return arquivo


def ler(arquivo: Path = ARQUIVO) -> dict[str, object]:
    resultado: dict[str, object] = json.loads(arquivo.read_text("utf-8"))
    return resultado
