"""As contas de pressão e de ajuste fiscal do Laboratório, sem rede."""

import itertools
import math
from datetime import date, timedelta

import pytest

from sacibras.modelos import ajuste


def _dias(n: int) -> list[date]:
    return [date(2020, 1, 1) + timedelta(days=i) for i in range(n)]


def test_o_dolar_repartido_fecha_com_o_total_e_acha_o_beta() -> None:
    n = 400
    fora = [((i * 37) % 11 - 5) / 10 for i in range(n)]
    daqui = [0.3 if 300 <= i < 320 else 0.0 for i in range(n)]  # um choque só do Brasil
    brasil = [1.5 * f + d for f, d in zip(fora, daqui, strict=True)]
    partes = ajuste.repartir_dolar(_dias(n), brasil, fora, janela=50, janela_beta=200)
    assert partes[0].dia == _dias(n)[199]  # o primeiro dia com a janela do β cheia
    antes = next(p for p in partes if p.dia == _dias(n)[290])
    assert antes.beta == pytest.approx(1.5) and antes.do_brasil == pytest.approx(0.0, abs=1e-9)
    ultimo = partes[-1]
    assert ultimo.total == pytest.approx(sum(brasil[-50:]))
    assert ultimo.de_fora + ultimo.do_brasil == pytest.approx(ultimo.total)
    # O choque de 20 dias × 0,3 fica quase todo na parte do Brasil (ele mexe um pouco no β).
    no_choque = next(p for p in partes if p.dia == _dias(n)[340])
    assert no_choque.do_brasil == pytest.approx(6.0, abs=0.5)


def test_variacoes_e_composta() -> None:
    a, b, c = date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 5)
    v = ajuste.variacoes({a: 5.0, b: 5.5, c: 5.0}, [a, b, c])
    assert v == pytest.approx([100 * math.log(1.1), -100 * math.log(1.1)])
    assert ajuste.composta(v[0]) == pytest.approx(10.0)


def test_faixa_do_brasil_contem_o_ponto_e_some_sem_movimento_de_fora() -> None:
    n = 600
    fora = [((i * 37) % 11 - 5) / 10 for i in range(n)]
    ruido = [((i * 53) % 7 - 3) / 20 for i in range(n)]
    brasil = [1.5 * f + r for f, r in zip(fora, ruido, strict=True)]
    lo, hi = ajuste.faixa_do_brasil(brasil, fora, janela=100, janelas_beta=(200, 400))
    beta, _, _ = ajuste.beta_com_intervalo(brasil, fora, 400)
    ponto = sum(brasil[-100:]) - beta * sum(fora[-100:])
    assert lo <= ponto <= hi


def test_maiores_altas_uma_por_episodio() -> None:
    totais = [0, 1, 9, 10, 8, 0, 0, 7, 0, 0, 3]
    partes = [
        ajuste.Reparticao(dia=d, total=float(t), de_fora=0.0, beta=1.0)
        for d, t in zip(_dias(len(totais)), totais, strict=True)
    ]
    altas = ajuste.maiores_altas(partes, quantas=3, afastamento=3)
    assert [p.total for p in altas] == [3.0, 7.0, 10.0]  # 9 e 8 são o mesmo episódio do 10


def test_divida_com_o_mesmo_primario_e_a_oficial() -> None:
    divida = {2013: 50.0, 2014: 56.0, 2015: 65.0}
    juro = {2014: 10.0, 2015: 12.0}
    g = {2014: 6.0, 2015: 4.0}
    primario = {2014: -1.0, 2015: -2.0}
    igual = ajuste.divida_com_outro_primario(divida, juro, g, primario, {}, 2014)
    assert igual == {2014: 56.0, 2015: 65.0}


def test_divida_com_outro_primario_rende_o_juro_do_ano() -> None:
    divida = {2013: 50.0, 2014: 56.0, 2015: 65.0, 2016: 70.0}
    juro = {2014: 10.0, 2015: 12.0, 2016: 12.0}
    g = {2014: 6.0, 2015: 4.0, 2016: 4.0}
    primario = {2014: -1.0, 2015: -2.0, 2016: -3.0}
    outra = ajuste.divida_com_outro_primario(
        divida, juro, g, primario, {2014: 0.0, 2015: 0.0}, 2014
    )
    assert outra[2014] == pytest.approx(55.0)
    # O ponto de 2014 rende 12 % contra 4 % de PIB, e somem os 2 pontos de 2015.
    assert outra[2015] == pytest.approx(65.0 - 1.0 * 1.12 / 1.04 - 2.0)
    # 2016 não está em `outro`: vale o primário que houve, e a diferença só rende.
    assert outra[2016] == pytest.approx(70.0 - (1.0 * 1.12 / 1.04 + 2.0) * 1.12 / 1.04)


def test_erro_por_horizonte() -> None:
    safras = {a: {a + 1: 2.0, a + 2: 3.0} for a in range(2000, 2010)}
    realizado = {a: 1.0 for a in range(2001, 2011)}
    realizado[2005] = 9.0
    um = ajuste.erro_por_horizonte(safras, realizado, 1)
    assert um is not None and um.anos == list(range(2001, 2011))
    assert um.media == pytest.approx((9 * 1.0 - 7.0) / 10) and um.otimistas == 9
    assert um.de < um.media < um.ate
    sem = ajuste.erro_por_horizonte(safras, realizado, 1, sem=[2005])
    assert sem is not None and sem.media == pytest.approx(1.0) and len(sem.anos) == 9
    dois = ajuste.erro_por_horizonte(safras, realizado, 2)
    assert dois is not None and dois.anos[0] == 2002  # 2011 não tem realizado
    assert ajuste.erro_por_horizonte({2000: {2001: 1.0}}, realizado, 1) is None
    assert ajuste.previsto_antes(safras, 2)[2002] == 3.0


def test_corridas_de_melhora_e_de_piora() -> None:
    primario = {1997: 0.2, 1998: 0.8, 1999: 1.9, 2000: 1.8, 2001: 1.7, 2002: 2.1, 2003: 0.9}
    primario |= {2010: 0.0, 2011: 5.0}  # depois de um buraco na série, começa de novo
    assert ajuste.corridas(primario) == [(1997, 1999), (2002, 2003), (2010, 2011)]
    assert ajuste.corridas(primario, minimo=0.1) == [
        (1997, 1999),
        (1999, 2001),
        (2001, 2002),
        (2002, 2003),
        (2010, 2011),
    ]


def test_meta_da_ldo_em_pct_do_pib() -> None:
    from sacibras import leis
    from sacibras.secoes.laboratorio_ajuste import janela_do_anuncio, meta_em_pct

    assert meta_em_pct(leis.MetaDaLDO("x", pct_do_pib=2.45), 1000.0) == 2.45
    assert meta_em_pct(leis.MetaDaLDO("x", reais_bi=-139.0), 6950.0) == pytest.approx(-2.0)
    assert meta_em_pct(leis.MetaDaLDO("x", reais_bi=10.0), None) is None
    assert sorted(leis.METAS_DAS_LDOS) == list(range(2002, 2027))
    # Anúncio de manhã numa terça: da segunda à quarta; à noite: da terça à quinta.
    assert janela_do_anuncio(date(2016, 6, 14), False) == (date(2016, 6, 13), date(2016, 6, 15))
    assert janela_do_anuncio(date(2016, 6, 14), True) == (date(2016, 6, 14), date(2016, 6, 16))
    # Sexta à noite: o primeiro pregão que vê é o de segunda.
    assert janela_do_anuncio(date(2016, 6, 17), True) == (date(2016, 6, 17), date(2016, 6, 21))


def _governo() -> tuple[float, dict[int, ajuste.AnoDaDivida], dict[int, float]]:
    from sacibras import relatorios

    proj = relatorios.PLDO_2027
    partida = proj[2026].divida
    governo = {
        a: ajuste.AnoDaDivida(
            x.implicita, ajuste.nominal(x.pib, x.deflator), x.primario + x.regionais
        )
        for a, x in proj.items()
        if a > 2026
    }
    return partida, governo, {a: proj[a].divida for a in governo}


def test_a_conta_da_divida_chega_a_do_governo_com_sobra_pequena_e_estavel() -> None:
    partida, governo, divida = _governo()
    sobra = ajuste.sobras(partida, governo, divida)
    assert all(0.3 < v < 1.0 for v in sobra.values())
    refeita = ajuste.caminho(partida, governo, sobra)
    assert all(abs(refeita[a] - divida[a]) < 1e-9 for a in divida)


def test_a_conta_repete_a_sensibilidade_do_tesouro() -> None:
    from sacibras import relatorios
    from sacibras.secoes.laboratorio_ajuste import _conferencia_com_o_tesouro

    partida, governo, divida = _governo()
    sobra = ajuste.sobras(partida, governo, divida)
    assert _conferencia_com_o_tesouro(partida, governo, sobra) < 0.4
    assert set(relatorios.PLDO_2027_SENSIBILIDADE) == {"pib", "primario"}


def test_juro_que_fecha_e_reparticao_que_soma() -> None:
    partida, governo, divida = _governo()
    sobra = ajuste.sobras(partida, governo, divida)
    outro = {
        a: ajuste.AnoDaDivida(x.juro + 0.5, x.nominal - 0.8, x.primario - 1.0)
        for a, x in governo.items()
        if a <= 2035
    }
    alvo = ajuste.caminho(partida, outro, sobra)
    x = outro[2027]
    juro = ajuste.juro_que_fecha(partida, alvo[2027], x.nominal, x.primario, sobra[2027])
    assert abs(juro - x.juro) < 1e-9
    partes = ajuste.repartir_a_diferenca(partida, governo, outro, sobra, 2035)
    assert abs(sum(partes.values()) - (alvo[2035] - divida[2035])) < 1e-9
    assert all(v > 0 for v in partes.values())
    assert ajuste.trocar(governo, outro, ()) == {a: governo[a] for a in outro}


def test_o_simulador_da_ldo_parte_do_projeto_e_tem_os_tres_botoes() -> None:
    from sacibras.secoes.laboratorio_ajuste import _simulador_da_ldo

    partida, governo, divida = _governo()
    sobra = ajuste.sobras(partida, governo, divida)
    mercado = {
        a: ajuste.AnoDaDivida(x.juro + 0.3, x.nominal - 1.0, x.primario - 0.9)
        for a, x in governo.items()
        if a <= 2035
    }
    sim = _simulador_da_ldo(
        partida, governo, mercado, sobra, {2035: 103.0}, {2025: 78.6}, (0.1, 0.6, 1.2), "fonte"
    )
    # a conta do navegador, com os controles em zero, é a linha do governo
    d = sim.divida_inicial
    for i, alvo in enumerate(sim.governo_divida):
        cresce = (1 + sim.crescimento[i] / 100) * (1 + sim.deflator[i] / 100)
        d = d * (1 + sim.juro[i] / 100) / cresce - sim.primario[i] + sim.sobra[i]
        assert abs(d - alvo) < 0.02
    assert sim.cenarios[0].rotulo == "Como no projeto"
    focus, historia = sim.cenarios[1], sim.cenarios[2]
    assert (focus.juro, focus.primario) == (0.3, -0.9)
    assert focus.crescimento < 0
    assert historia.primario == -0.6
    assert sim.meta[0] == 0.5


def test_o_primario_requerido_do_governo_e_o_primario_mais_a_alta_da_divida() -> None:
    from sacibras import relatorios

    proj = relatorios.PLDO_2027
    for a, grafico in relatorios.PLDO_2027_REQUERIDO.items():
        refeito = proj[a].primario + proj[a].divida - proj[a - 1].divida
        # 2027 é o ano em que o gráfico e a tabela do anexo não batem (2,2 contra 2,4)
        assert abs(refeito - grafico) < (0.25 if a == 2027 else 0.11)


def test_o_equilibrio_de_2027_parte_do_projeto_e_soma_a_meta_com_o_desconto() -> None:
    from sacibras import relatorios
    from sacibras.secoes.laboratorio_ajuste import equilibrio_2027

    eq = equilibrio_2027()
    assert eq.ano == 2027
    assert eq.partidas[0].valor == relatorios.PLOA_2027_PRIMARIO_BI
    # o resultado com os descontos que o projeto apresenta é o efetivo mais o desconto
    assert abs(eq.partidas[0].valor + eq.desconto_meta - relatorios.PLOA_2027_PARA_META_BI) < 0.05
    assert eq.meta == pytest.approx(73.2)
    assert eq.meta_piso == pytest.approx(36.6)
    # meta de 0,50 % do PIB, no PIB do projeto
    assert abs(eq.meta / eq.pib * 100 - 0.5) < 0.01
    ids = [p.id for p in eq.propostas]
    assert len(ids) == len(set(ids))
    for p in eq.propostas:
        assert p.nome and p.conta and p.fonte and p.efeito != 0
        if p.faixa:
            assert p.faixa[0] <= p.efeito <= p.faixa[1]
    # o mínimo só com a inflação: R$ 1.700 em vez de R$ 1.741, R$ 413,2 mi por real
    minimo = next(p for p in eq.propostas if p.id == "minimo-inpc")
    assert minimo.efeito == pytest.approx(16.9)
    assert minimo.propria


def test_o_equilibrio_anda_no_tempo_ate_2035() -> None:
    from sacibras import relatorios
    from sacibras.secoes.laboratorio_ajuste import _pib_nominal, equilibrio_2027

    eq = equilibrio_2027()
    assert eq.anos[0] == eq.ano and eq.anos[-1] == 2035
    assert len(eq.requerido) == len(eq.anos)
    governo, ifi = eq.partidas
    assert len(governo.trajetoria) == len(ifi.trajetoria) == len(eq.anos)
    # 2027 é o valor em R$ bi de cada partida; depois, o anexo de metas e a Tabela 17 da IFI
    assert governo.trajetoria[0] == pytest.approx(governo.valor / eq.pib * 100, abs=0.001)
    assert ifi.trajetoria[0] == pytest.approx(ifi.valor / eq.pib * 100, abs=0.001)
    assert governo.trajetoria[-1] == relatorios.PLDO_2027[2035].primario
    assert ifi.trajetoria[-1] == relatorios.IFI_PRIMARIO_CENARIO_BASE[2035]
    pib = _pib_nominal()
    por_id = {p.id: p for p in eq.propostas}
    for p in eq.propostas:
        assert len(p.serie) == len(eq.anos) and p.quando
        assert p.serie[0] == pytest.approx(p.efeito / eq.pib * 100, abs=0.001)
    # só em 2027: nada depois
    assert all(v == 0 for v in por_id["compensacoes"].serie[1:])
    # até 2030: nada de 2031 em diante
    comprev = por_id["comprev"].serie
    assert comprev[3] > 0 and all(v == 0 for v in comprev[4:])
    # com a soma até 2030 do governo, os quatro anos voltam à soma (em R$ bi)
    emendas = por_id["emendas-30"]
    soma = sum(v / 100 * pib[a] for a, v in zip(eq.anos[:4], emendas.serie[:4], strict=True))
    assert soma == pytest.approx(74.2, abs=0.2)
    # o mínimo só com a inflação: cada ano sem ganho real soma ao anterior
    minimo = por_id["minimo-inpc"].serie
    assert all(b > a for a, b in itertools.pairwise(minimo))
    assert minimo[1] == pytest.approx(minimo[0] * (2.4 + 2.3) / 2.4, abs=0.002)


def test_as_propostas_ajustaveis_e_os_limites_das_obrigatorias() -> None:
    from sacibras import relatorios
    from sacibras.secoes.laboratorio_ajuste import equilibrio_2027

    eq = equilibrio_2027()
    por_id = {p.id: p for p in eq.propostas}
    # Caio, 14/12/2026: reajuste do Bolsa Família para baixo e corte maior no fundo eleitoral
    for id in ("csll-bancos", "fundos-partidos", "emendas-30", "minimo-inpc", "servidores"):
        a = por_id[id].ajuste
        assert a is not None
        assert a.minimo <= a.padrao <= a.maximo and a.minimo <= a.zero <= a.maximo
        assert a.padrao != a.zero and "{v}" in a.formato
        # o botão anda em passos que caem no valor de quem estimou
        assert (a.padrao - a.minimo) / a.passo == pytest.approx(
            round((a.padrao - a.minimo) / a.passo)
        )
    assert por_id["fundos-partidos"].ajuste.maximo == 100  # type: ignore[union-attr]
    # os limites das obrigatórias: 1 % da base em 2027, somando a cada ano
    inss = por_id["inss-limite"]
    assert inss.grupo == relatorios.OBRIGATORIAS and inss.propria
    assert inss.efeito == pytest.approx(relatorios.PLOA_2027_RGPS_BI / 100, abs=0.05)
    assert inss.serie[3] == pytest.approx(4 * inss.serie[0], abs=0.003)
    assert "1.218,7" in inss.conta


def test_so_propostas_que_melhoram_o_primario_e_explicadas() -> None:
    """Caio, 16/12/2026: *"pode retirar as opções de gastos que vão aumentar ao invés de
    diminuir o déficit"* e *"deixe mais intuitivo os textos, com explicações"*."""
    from sacibras.secoes.laboratorio_ajuste import equilibrio_2027

    eq = equilibrio_2027()
    assert {g.nome for g in eq.grupos} == {p.grupo for p in eq.propostas}
    assert all(g.explica for g in eq.grupos)
    assert all(p.explica for p in eq.partidas)
    for p in eq.propostas:
        assert p.efeito > 0 and p.explica, p.id
        assert all(v >= 0 for v in p.serie), p.id
        a = p.ajuste
        if a:
            # o botão nunca vira a proposta do avesso: do zero para um lado só
            assert a.minimo == a.zero or a.maximo == a.zero, p.id
    assert {p.lado for p in eq.propostas} == {"receita", "gasto"}


def test_cada_proposta_aponta_uma_peca_que_o_site_tem() -> None:
    from sacibras import organizacao
    from sacibras.secoes.laboratorio_ajuste import equilibrio_2027

    eq = equilibrio_2027()
    com_elo = [p for p in eq.propostas if p.ver]
    assert len(com_elo) >= 15
    for p in com_elo:
        assert p.ver is not None
        assunto, peca = p.ver.endereco.removeprefix("#").split("/")
        campo = {"g-": "graficos", "t-": "tabelas"}[peca[:2]]
        juntos = "juntos" if campo == "graficos" else "tabelas_juntas"
        ids = {
            i
            for parte in organizacao.PARTES[assunto]
            for i in [
                *getattr(parte, campo),
                *(x for v in getattr(parte, juntos).values() for x in v),
            ]
        }
        assert peca[2:] in ids, p.ver.endereco


def test_o_simulador_da_ldo_leva_o_equilibrio() -> None:
    from sacibras.secoes.laboratorio_ajuste import _simulador_da_ldo

    partida, governo, divida = _governo()
    sobra = ajuste.sobras(partida, governo, divida)
    sim = _simulador_da_ldo(
        partida, governo, governo, sobra, {2035: 103.0}, {2025: 78.6}, (0.1, 0.6, 1.2), "fonte"
    )
    assert sim.equilibrio is not None
    assert sim.equilibrio.propostas


def test_o_focus_do_primario_vai_como_referencia_nos_anos_que_ele_tem() -> None:
    from sacibras.secoes.laboratorio_ajuste import equilibrio_2027

    sem = equilibrio_2027()
    assert sem.focus_primario == []
    eq = equilibrio_2027({2026: -0.5, 2027: -0.6, 2028: -0.4, 2029: -0.2}, "Banco Central, Focus")
    assert eq.focus_primario[:3] == [-0.6, -0.4, -0.2]
    assert all(v is None for v in eq.focus_primario[3:])
    assert len(eq.focus_primario) == len(eq.anos)
    assert "Focus" in eq.fonte
