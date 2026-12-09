"""O custo, os prazos e os riscos fiscais da dívida: as planilhas do BC lidas com dados
fabricados, as contas novas e os números lidos à mão conferidos contra o próprio anexo."""

from __future__ import annotations

import io
from datetime import date
from typing import Any

import openpyxl  # type: ignore[import-untyped]
import pytest

from sacibras import relatorios
from sacibras.fontes import bcb_fiscal, tesouro_execucao_divida
from sacibras.modelos import divida
from sacibras.secoes import fiscal, riscos


def _planilha(aba: str, linhas: list[list[Any]]) -> bytes:
    livro = openpyxl.Workbook()
    folha = livro.active
    folha.title = aba
    for linha in linhas:
        folha.append(linha)
    saida = io.BytesIO()
    livro.save(saida)
    return saida.getvalue()


# O desenho das tabelas especiais: o ano só em algumas colunas (às vezes no meio do ano), o
# mês duas linhas abaixo, rótulos com espaços e nota de rodapé.
CABECALHO = [
    ["Dívida bruta do governo geral"],
    ["Taxa de juros implícita - Taxa acumulada em doze meses"],
    [],
    ["Discriminação", None, 2025, 2026, None, 2026],
    [],
    [None, None, "Novembro", "Dezembro", "Janeiro", "Fevereiro"],
]


def test_taxa_implicita_le_as_datas_em_sequencia() -> None:
    # A primeira coluna (nov) leva o ano 2025; o "2026" de dezembro é rótulo deslocado.
    cabecalho = [list(x) for x in CABECALHO]
    cabecalho[3] = ["Discriminação", None, 2025, None, 2026, None]
    conteudo = _planilha(
        "DBGG_12meses",
        [
            *cabecalho,
            [],
            ["Dívida bruta total", None, 12.5, 12.7, "-  ", 13.0],
            ["   Governo Federal1/", None, 1.0, 1.0, 1.0, 1.0],
        ],
    )
    assert bcb_fiscal.ler_taxa_implicita(conteudo) == [
        (date(2025, 11, 1), 12.5),
        (date(2025, 12, 1), 12.7),
        (date(2026, 2, 1), 13.0),
    ]


def test_taxa_implicita_recusa_mes_fora_da_sequencia() -> None:
    cabecalho = [list(x) for x in CABECALHO]
    cabecalho[5] = [None, None, "Novembro", "Janeiro", "Fevereiro", "Março"]
    conteudo = _planilha("DBGG_12meses", [*cabecalho, ["Dívida bruta total", None, 1, 2, 3, 4]])
    with pytest.raises(bcb_fiscal.PlanilhaMudouError):
        bcb_fiscal.ler_taxa_implicita(conteudo)


def test_cronograma_le_so_o_bloco_do_governo_geral() -> None:
    faixas = [
        "até 1 ano",
        "entre 1 e 3 anos",
        "entre 3 e 5 anos",
        "entre 5 e 10 anos",
        "entre 10 e 20 anos",
        "após 20 anos",
    ]

    def bloco(total: float) -> list[list[Any]]:
        return [
            ["  Dívida bruta total", None, total, total, total, total],
            *[[f"     Vencimento {f}", None, 10.0, 10.0, 10.0, 10.0] for f in faixas],
        ]

    conteudo = _planilha(
        "Cronograma_DBGG",
        [*CABECALHO, [], *bloco(100.0), ["Governo Federal1/"], *bloco(90.0)],
    )
    total, por_faixa = bcb_fiscal.ler_cronograma(conteudo)
    assert total[-1] == (date(2026, 2, 1), 100.0)
    assert set(por_faixa) == set(faixas)
    assert divida.parcela(por_faixa["até 1 ano"], total)[0][1] == pytest.approx(10.0)


def test_prazos_da_divida_somam_cem_e_juntam_as_faixas_longas() -> None:
    d = date(2026, 9, 1)
    faixas = {
        "até 1 ano": [(d, 30.0)],
        "entre 1 e 3 anos": [(d, 20.0)],
        "entre 3 e 5 anos": [(d, 20.0)],
        "entre 5 e 10 anos": [(d, 15.0)],
        "entre 10 e 20 anos": [(d, 10.0)],
        "após 20 anos": [(d, 5.0)],
    }
    partes = fiscal.prazos_da_divida([(d, 100.0)], faixas)
    assert sum(p[0][1] for p in partes.values()) == pytest.approx(100.0)
    assert partes["mais-de-10"][0][1] == pytest.approx(15.0)


def test_juros_sobre_receita_soma_doze_meses_seguidos() -> None:
    meses = [date(2025 + (m // 12), m % 12 + 1, 1) for m in range(14)]
    juros = [(d, 10.0) for d in meses]
    receita = [(d, 40.0) for d in meses]
    saida = divida.juros_sobre_receita(juros, receita)
    # Os 12 primeiros meses fecham a primeira soma; daí, um ponto por mês.
    assert [d for d, _ in saida] == meses[11:]
    assert saida[0][1] == pytest.approx(25.0)
    # Mês faltando na receita: não há soma curta.
    sem_um = [p for p in receita if p[0] != meses[5]]
    assert divida.juros_sobre_receita(juros, sem_um) == []


def test_diferenca_de_conceito_no_ano_mais_novo_em_comum() -> None:
    fmi = {2023: 84.0, 2024: 87.0, 2025: 93.3, 2026: 97.0}
    bc = {2023: 73.8, 2024: 76.3, 2025: 78.6}
    assert divida.diferenca_de_conceito(fmi, bc, ate=2025) == (2025, pytest.approx(14.7))
    assert divida.diferenca_de_conceito(fmi, bc, ate=2024) == (2024, pytest.approx(10.7))
    assert divida.diferenca_de_conceito(fmi, {}, ate=2025) is None


def test_tabela_de_governanca_brasil_primeiro_e_faixa_na_nota() -> None:
    dados: dict[tuple[str, str], dict[int, float]] = {
        ("BRA", "GOV_WGI_GE.SC"): {2015: 53.2, 2025: 51.6},
        ("BRA", "GOV_WGI_RL.SC"): {2015: 55.2, 2025: 50.6},
        ("BRA", "GOV_WGI_GE.SC_LB"): {2025: 44.2},
        ("BRA", "GOV_WGI_GE.SC_UB"): {2025: 59.0},
        ("BRA", "GOV_WGI_RL.SC_LB"): {2025: 46.5},
        ("BRA", "GOV_WGI_RL.SC_UB"): {2025: 54.7},
        ("CHL", "GOV_WGI_GE.SC"): {2025: 73.7},
    }
    nomes = {iso: iso for iso in riscos.PARES_DE_GOVERNANCA}
    tabela = riscos.tabela_de_governanca(dados, nomes)
    assert tabela is not None
    assert [x.rotulo for x in tabela.linhas] == ["Brasil, 2025", "Brasil, 2015", "CHL"]
    assert tabela.linhas[0].valores[:2] == [52.0, 51.0]
    assert "de 44 a 59" in tabela.nota
    assert riscos.tabela_de_governanca({}, nomes) is None


def test_numeros_do_anexo_de_riscos_conferem_com_o_texto() -> None:
    # Tabela 26: "Total 2.273,2" em 2025 e "2.660,4" em 2024.
    assert sum(relatorios.ACOES_JUDICIAIS[2025]) == pytest.approx(2273.2)
    assert sum(relatorios.ACOES_JUDICIAIS[2024]) == pytest.approx(2660.5, abs=0.2)
    # Tabela 27: "Percentual da Despesa Primária Total ... 3,2% 4,2% 4,6%".
    for ano, esperado in [(2023, 7.1), (2024, 3.2), (2025, 4.2), (2026, 4.6)]:
        pago, despesa = relatorios.SENTENCAS_PAGAS[ano]
        assert pago / despesa * 100 == pytest.approx(esperado, abs=0.05)
    # Tabela 2: as linhas usadas batem com a tabela 26.
    possivel, provavel = relatorios.RISCOS_FISCAIS[0], relatorios.RISCOS_FISCAIS[1]
    assert (possivel.ultimo, provavel.ultimo) == relatorios.ACOES_JUDICIAIS[2025]


def test_projecao_do_inss_fecha_receita_menos_despesa() -> None:
    for receita, despesa, necessidade in relatorios.RGPS_PROJECAO.values():
        assert despesa - receita == pytest.approx(necessidade, abs=0.015)


def _csv_da_execucao(linhas: list[list[str]]) -> bytes:
    cabecalho = (
        "Exercício;Tipo de Dívida;Modalidade da Dívida;Carteira;Movimentação Financeira;"
        "Grupo Despesa Código Grupo;Grupo Despesa Nome;Natureza Despesa Detalhada Código;"
        "Natureza Despesa Detalhada Nome;janeiro;fevereiro;março;abril;maio;junho;julho;"
        "agosto;setembro;outubro;novembro;dezembro;;;"
    )
    return "\r\n".join([cabecalho, *(";".join(x) for x in linhas)]).encode("cp1252")


def _linha(ano: str, mov: str, nome: str, meses: list[str]) -> list[str]:
    vazios = [" "] * (12 - len(meses))
    return [ano, "Interna", "Mobiliária", "MERCADO", mov, "2", "X", "1", nome, *meses, *vazios]


def test_execucao_da_divida_separa_juros_correcao_e_rolagem() -> None:
    conteudo = _csv_da_execucao(
        [
            _linha("2024", "Juros e Encargos", "JUROS DA DIVIDA MOBILIARIA", ["1.000.000,00"] * 12),
            _linha("2024", "Principal", "ATUALIZACAO MONETARIA DIVIDA MOB.REFINANCIADA", ["5,00"]),
            _linha("2024", "Principal", "REFINANCIAMENTO PRINCIPAL DIVIDA MOBILIARIA", ["7,00"]),
            _linha("2024", "Principal", "RESGATE DA DIVIDA MOBILIARIA", ["-", "3,00"]),
            # Cobertura do resultado do BC: não é juro da dívida, fica de fora.
            _linha("2024", "Juros e Encargos", "COBERTURA DO RESULTADO NEGATIVO DO BANCO", ["9"]),
            # Antes de 2014 a correção não vem separada: não entra.
            _linha("2012", "Principal", "ATUALIZACAO MONETARIA DA DIV.MOB.RESGATADA", ["1,00"]),
            _linha("2025", "Juros e Encargos", "JUROS DA DIVIDA MOBILIARIA", ["2.000.000,00"] * 2),
        ]
    )
    saida = tesouro_execucao_divida.ler(conteudo)
    # O último mês com juros (fev/2025) é descartado por incompleto.
    assert saida["juros"][-1] == (date(2025, 1, 1), 2.0)
    assert saida["juros"][0] == (date(2024, 1, 1), 1.0)
    assert saida["correcao"][0][0] == date(2024, 1, 1)
    assert saida["correcao"][0][1] == pytest.approx(5e-6)
    assert saida["rolado"][0][1] == pytest.approx(7e-6)
    assert dict(saida["resgatado"])[date(2024, 2, 1)] == pytest.approx(3e-6)


def test_execucao_da_divida_avisa_quando_a_coluna_some() -> None:
    with pytest.raises(tesouro_execucao_divida.ArquivoMudouError):
        tesouro_execucao_divida.ler("Exercício;Outra\r\n2024;1".encode("cp1252"))


def test_soma_de_12_meses_pula_mes_que_falta() -> None:
    meses = [date(2025, m, 1) for m in range(1, 13)]
    assert divida.soma_de_12_meses([(d, 1.0) for d in meses]) == [(meses[-1], 12.0)]
    assert divida.soma_de_12_meses([(d, 1.0) for d in meses if d.month != 5]) == []


def _pago_e_receita(meses: int) -> tuple[dict[date, float], dict[date, float]]:
    datas = [date(2010 + m // 12, m % 12 + 1, 1) for m in range(meses)]
    # Pago em degraus que sobem 1 % ao mês; receita 0,5 % ao mês.
    pago = {d: 100.0 * 1.01**i for i, d in enumerate(datas)}
    receita = {d: 400.0 * 1.005**i for i, d in enumerate(datas)}
    return pago, receita


def test_estimar_o_pago_mantem_o_ultimo_e_divide_pela_receita_nova() -> None:
    pago, receita = _pago_e_receita(150)
    ultimo = max(pago)
    # A receita sai 3 meses depois do pago.
    novos = [
        date(ultimo.year + (ultimo.month + k - 1) // 12, (ultimo.month + k - 1) % 12 + 1, 1)
        for k in (1, 2, 3)
    ]
    for i, d in enumerate(novos, start=1):
        receita[d] = receita[ultimo] * 1.005**i
    est = divida.estimar_o_pago(pago, receita)
    assert [e[0] for e in est] == novos
    for d, v, baixo, alto in est:
        assert v == pytest.approx(pago[ultimo] / receita[d] * 100)
        assert baixo <= alto


def test_estimar_o_pago_sem_casos_suficientes_nao_estima() -> None:
    pago, receita = _pago_e_receita(30)
    assert divida.estimar_o_pago(pago, receita) == []
    assert divida.estimar_o_pago({}, {}) == []


def test_erro_de_manter_o_ultimo_e_estimativa_menos_realizado() -> None:
    pago, receita = _pago_e_receita(40)
    erros = divida.erros_de_manter_o_ultimo(pago, receita, date(2010, 1, 1))
    origem, erro = erros[1][0]
    alvo = date(origem.year + origem.month // 12, origem.month % 12 + 1, 1)
    esperado = (pago[origem] - pago[alvo]) / receita[alvo] * 100
    assert erro == pytest.approx(esperado)
    # Pago sobe: manter o último subestima, o erro é negativo.
    assert erro < 0


def test_execucao_por_fonte_separa_o_que_veio_de_titulos_novos() -> None:
    cabecalho = (
        "Exercicio;Tipo de Dívida;Modalidade da Dívida;Carteira;Tipo de Fonte;Fonte SOF Código;"
        "Fonte Recursos Código;Fonte Recursos Nome;Movimentação Financeira;"
        "Natureza Despesa Detalhada Código;Natureza Despesa Detalhada Nome; Saldo Atual "
    )

    def linha(ano: str, fonte: str, mov: str, nome: str, valor: str) -> str:
        return ";".join(
            [ano, "Interna", "Mobiliária", "MERCADO", "F", "1", "1", fonte, mov, "1", nome, valor]
        )

    conteudo = "\r\n".join(
        [
            cabecalho,
            linha(
                "2025",
                "DEM.APL.REC.TIT.TN,EXC.REFIN.DIV.PUB.",
                "Juros e Encargos",
                "JUROS DA DIVIDA MOBILIARIA",
                "90.000.000,00",
            ),
            linha(
                "2025",
                "REFINANCIAMENTO DA DIVIDA PUBLICA FEDERAL",
                "Principal",
                "ATUALIZACAO MONETARIA DIVIDA MOB.REFINANCIADA",
                "50.000.000,00",
            ),
            linha(
                "2025",
                "RESULTADO DO BANCO CENTRAL",
                "Juros e Encargos",
                "JUROS DA DIVIDA MOBILIARIA",
                "10.000.000,00",
            ),
            # O principal e a cobertura do resultado do BC ficam de fora.
            linha(
                "2025",
                "REFINANCIAMENTO DA DIVIDA PUBLICA FEDERAL",
                "Principal",
                "REFINANCIAMENTO PRINCIPAL DIVIDA MOBILIARIA",
                "999.000.000,00",
            ),
            linha(
                "2025",
                "RESULTADO DO BANCO CENTRAL",
                "Principal",
                "COBERTURA DO RESULTADO NEGATIVO DO BANCO CENTRAL",
                "77.000.000,00",
            ),
        ]
    ).encode("cp1252")
    total, titulos = tesouro_execucao_divida.ler_por_fonte(conteudo)[2025]
    assert total == pytest.approx(150.0)
    assert titulos == pytest.approx(140.0)


def test_pagos_somam_juros_e_correcao_so_onde_a_correcao_existe() -> None:
    caixa = {
        "juros": [(date(2013, 12, 1), 5.0), (date(2014, 1, 1), 10.0)],
        "correcao": [(date(2014, 1, 1), 4.0)],
        "rolado": [],
        "resgatado": [],
    }
    assert riscos.pagos_no_mes(caixa) == [(date(2014, 1, 1), 14.0)]


def test_tabela_de_juros_tem_um_periodo_por_visao_e_blocos_separados() -> None:
    meses = [date(2014 + m // 12, m % 12 + 1, 1) for m in range(14 * 12 + 5)]  # até mai/2028
    caixa = {
        "juros": [(d, 10.0) for d in meses],
        "correcao": [(d, 5.0) for d in meses],
        "rolado": [(d, 100.0) for d in meses],
        "resgatado": [],
    }
    mensal = [(d, 1.0) for d in meses]
    receita = [(d, 100.0) for d in meses]
    tabela = riscos.tabela_de_juros(
        caixa, mensal, receita, mensal, {2020: (1800.0, 1500.0)}, "fonte"
    )
    assert tabela is not None
    rotulos = [v.rotulo for v in tabela.visoes]
    assert rotulos[0] == "12 meses até mai/2028" and rotulos[1] == "2027"
    assert tabela.colunas == ["R$ bilhões", "% da receita"]
    assert tabela.linhas == tabela.visoes[0].linhas
    por_rotulo = {x.rotulo: x for x in tabela.visoes[rotulos.index("2020")].linhas}
    # Total pago = juros + correção: (10 + 5) × 12 = 180 milhões, 15 % da receita de 100 × 12.
    assert por_rotulo["Total pago"].valores == [0.2, 15.0]
    # Títulos novos, da fonte anual: 1.500 milhões = R$ 1,5 bi, 125 % da receita de 1.200.
    assert por_rotulo["Com títulos novos"].valores == [1.5, 125.0]
    assert por_rotulo["Principal rolado"].grupo == "Rolagem"
    # A fonte do dinheiro é anual: no período aberto a linha nem aparece.
    assert "Com títulos novos" not in [x.rotulo for x in tabela.visoes[0].linhas]
    assert {x.grupo for x in tabela.visoes[0].linhas} == {
        "O que rendeu",
        "O que se pagou",
        "De onde veio o dinheiro",
        "Rolagem",
    }
