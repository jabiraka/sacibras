"""A dinâmica da dívida: de onde ela parte e o que a move.

    d₊₁ = d · (1 + i) / ((1 + g) · (1 + π)) − p

`d` é a dívida em % do PIB, `i` o juro nominal que ela paga, `g` o crescimento real do PIB,
`π` a inflação e `p` o resultado primário em % do PIB (superávit positivo). A conta é feita
aqui para a linha de base e refeita no navegador quando a pessoa mexe nos controles.
"""

from __future__ import annotations

from datetime import date

from sacibras.tipos import Ponto


def trajetoria(
    inicial: float,
    juro: list[float],
    crescimento: list[float],
    inflacao: list[float],
    primario: list[float],
) -> list[float]:
    """A dívida (% do PIB) ao fim de cada ano, dadas as hipóteses ano a ano (todas em %)."""
    divida, saida = inicial, []
    for i, g, pi, p in zip(juro, crescimento, inflacao, primario, strict=True):
        divida = divida * (1 + i / 100) / ((1 + g / 100) * (1 + pi / 100)) - p
        saida.append(divida)
    return saida


def estender(valores: dict[int, float], anos: list[int]) -> list[float]:
    """Um valor por ano de `anos`: o do Focus onde existe, e o último conhecido daí em diante."""
    saida: list[float] = []
    ultimo = valores[min(valores)]
    for ano in anos:
        ultimo = valores.get(ano, ultimo)
        saida.append(ultimo)
    return saida


def _doze_meses(mensal: list[Ponto]) -> dict[date, float]:
    """{mês: soma dos 12 meses até ele}, só com os 12 meses seguidos na série."""
    por_mes = dict(mensal)
    saida: dict[date, float] = {}
    for d in sorted(por_mes):
        meses = [date(d.year - (d.month <= k), (d.month - k - 1) % 12 + 1, 1) for k in range(12)]
        if all(m in por_mes for m in meses):
            saida[d] = sum(por_mes[m] for m in meses)
    return saida


def soma_de_12_meses(mensal: list[Ponto]) -> list[Ponto]:
    """A soma dos 12 meses até cada mês, só onde os 12 meses estão seguidos na série."""
    return sorted(_doze_meses(mensal).items())


def juros_sobre_receita(juros_mes: list[Ponto], receita_mes: list[Ponto]) -> list[Ponto]:
    """Quanto da receita de 12 meses foi para os juros de 12 meses (%), mês a mês.

    Os dois fluxos mensais na mesma unidade (R$ milhões correntes); só os meses em que as
    duas somas de 12 meses estão completas."""
    juros, receita = _doze_meses(juros_mes), _doze_meses(receita_mes)
    return [(d, juros[d] / receita[d] * 100) for d in sorted(juros) if receita.get(d)]


def diferenca_de_conceito(
    outra: dict[int, float], bc: dict[int, float], ate: int
) -> tuple[int, float] | None:
    """(ano, outra − bc) no ano mais novo, até `ate`, em que as duas medidas existem: quanto
    a dívida de outro conceito (a do FMI) passa a do Banco Central no mesmo ano."""
    comuns = [a for a in outra if a in bc and a <= ate]
    if not comuns:
        return None
    ano = max(comuns)
    return ano, outra[ano] - bc[ano]


def parcela(parte: list[Ponto], total: list[Ponto]) -> list[Ponto]:
    """A parte como % do total, nas datas em que os dois existem."""
    todo = dict(total)
    return [(d, v / todo[d] * 100) for d, v in parte if todo.get(d)]


# ----------------------------------------------------------------------- o pago, até hoje
#
# O orçamento da dívida chega com seis meses de atraso (arquivo semestral); a receita e os juros
# por competência chegam ao mês corrente. Testado em 09/12/2026, de 2011 em diante, com
# origens e horizontes de 1 a 12 meses: manter o último 12 meses pago e dividi-lo pela receita
# de cada mês novo erra menos que escalar pelos juros por competência ou pelo padrão sazonal do
# próprio pago (a 5 meses, erro médio de 1,7 pp da receita contra 2,5 e 2,1). Quanto mais
# fundo, pior: a competência não traz informação sobre o pago além do último dado. A faixa vem
# do erro desse mesmo método nas datas passadas.

DESDE_DA_CALIBRACAO = date(2011, 1, 1)
DESDE_DA_ERA_RECENTE = date(2021, 1, 1)
"""Calibrada só até 2020, a faixa de 80 % cobriu 54 % a 67 % dos erros de 2021 em diante (juro
alto, pagamento mais irregular): por isso a faixa nunca é mais estreita que a dos anos recentes."""
MINIMO_DE_CASOS = 30
HORIZONTE_MAXIMO = 12


def _somar_meses(d: date, n: int) -> date:
    m = d.month - 1 + n
    return date(d.year + m // 12, m % 12 + 1, 1)


def _quantil(ordenados: list[float], p: float) -> float:
    """Quantil por interpolação linear; `ordenados` não vazio e em ordem crescente."""
    posicao = p * (len(ordenados) - 1)
    baixo = int(posicao)
    alto = min(baixo + 1, len(ordenados) - 1)
    return ordenados[baixo] + (ordenados[alto] - ordenados[baixo]) * (posicao - baixo)


def erros_de_manter_o_ultimo(
    pago12: dict[date, float], receita12: dict[date, float], desde: date
) -> dict[int, list[tuple[date, float]]]:
    """{meses à frente: [(mês de origem, estimativa − realizado)]}, em pp da receita.

    A estimativa é o pago de 12 meses da origem sobre a receita de 12 meses do mês de destino,
    que é o que se sabe hoje; o realizado é o pago que veio depois."""
    saida: dict[int, list[tuple[date, float]]] = {h: [] for h in range(1, HORIZONTE_MAXIMO + 1)}
    for origem in sorted(pago12):
        if origem < desde:
            continue
        for h in saida:
            alvo = _somar_meses(origem, h)
            if alvo in pago12 and receita12.get(alvo):
                saida[h].append((origem, (pago12[origem] - pago12[alvo]) / receita12[alvo] * 100))
    return saida


def estimar_o_pago(
    pago12: dict[date, float], receita12: dict[date, float]
) -> list[tuple[date, float, float, float]]:
    """[(mês, estimativa, ponta de baixo, ponta de cima)] em % da receita, dos meses em que a
    receita já saiu e o pago ainda não, até 12 meses depois do último pago.

    As pontas são o que o erro do método deixou de fora em 80 % dos casos (do 10º ao 90º
    percentil), na amostra toda e na dos anos recentes, a que for mais larga."""
    if not pago12:
        return []
    ultimo = max(pago12)
    todos = erros_de_manter_o_ultimo(pago12, receita12, DESDE_DA_CALIBRACAO)
    recentes = erros_de_manter_o_ultimo(pago12, receita12, DESDE_DA_ERA_RECENTE)
    saida = []
    for h in range(1, HORIZONTE_MAXIMO + 1):
        alvo = _somar_meses(ultimo, h)
        if not receita12.get(alvo) or len(todos[h]) < MINIMO_DE_CASOS:
            continue
        estimativa = pago12[ultimo] / receita12[alvo] * 100
        amostras = [sorted(e for _, e in todos[h])]
        if len(recentes[h]) >= MINIMO_DE_CASOS // 2:
            amostras.append(sorted(e for _, e in recentes[h]))
        erro_baixo = min(_quantil(a, 0.1) for a in amostras)
        erro_alto = max(_quantil(a, 0.9) for a in amostras)
        # realizado = estimativa − erro
        saida.append((alvo, estimativa, estimativa - erro_alto, estimativa - erro_baixo))
    return saida
