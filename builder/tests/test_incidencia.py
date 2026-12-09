"""O imposto por décimo de renda: a conta (`modelos/incidencia.py`), a TRU com os insumos e o
resultado guardado (`dados/incidencia.json`)."""

from __future__ import annotations

from typing import Any

import pytest

from sacibras.dados.pof_tru import GRUPOS, aliquota_do_grupo
from sacibras.fontes import ibge_tru
from sacibras.fontes.ibge_pof import EDICOES, Familia
from sacibras.fontes.ibge_tru import Matrizes, Produto
from sacibras.modelos import incidencia
from sacibras.secoes import impostos


def _familias() -> list[Familia]:
    """Cem famílias de uma pessoa, renda de 100 a 10.000, gasto de 90 % da renda no grupo de
    comer fora e IR de 10 % acima de 5.000."""
    saida = []
    for i in range(1, 101):
        renda = 100.0 * i
        saida.append(
            Familia(
                peso=1.0,
                moradores=1,
                renda=renda,
                consumo={"A201": 0.9 * renda},
                ir=0.1 * renda if renda > 5000 else 0.0,
                salario_privado_com_inss=renda / 2,
            )
        )
    return saida


def test_cada_decimo_tem_dez_por_cento_das_pessoas() -> None:
    d = incidencia.decimos(_familias(), {"A201": 10.0})
    assert len(d) == 10
    assert all(x.pessoas == pytest.approx(10) for x in d)
    assert d[0].renda_por_pessoa < d[-1].renda_por_pessoa


def test_os_blocos_sao_imposto_sobre_renda() -> None:
    d = incidencia.decimos(_familias(), {"A201": 10.0}, patronal=0.0)
    # Consumo: 90 % da renda × 10 % de imposto, em todos.
    assert all(x.em_renda["consumo"] == pytest.approx(9.0) for x in d)
    assert d[0].em_renda["renda"] == 0 and d[-1].em_renda["renda"] == pytest.approx(10.0)
    assert d[0].em_gasto["consumo"] == pytest.approx(10.0)


def test_o_inss_do_patrao_entra_no_imposto_e_na_renda() -> None:
    d = incidencia.decimos(_familias(), {"A201": 0.0}, patronal=0.2)
    # 20 % de metade da renda, sobre a renda mais a contribuição: 10 / 110.
    assert d[0].em_renda["patronal"] == pytest.approx(100 * 10 / 110)


def test_a_faixa_contem_a_conta_central() -> None:
    familias = _familias()
    for i, f in enumerate(familias):
        f.replicas = [1.0 + (i % 3) * 0.1, 1.0 - (i % 2) * 0.1, 1.0]
    central = incidencia.decimos(familias, {"A201": 10.0})
    fx = incidencia.faixa(familias, {"A201": 10.0})
    for d, inf, sup in zip(central, fx.inferior, fx.superior, strict=True):
        assert inf <= d.total <= sup
    for d, inf, sup in zip(central, fx.inferior_bi, fx.superior_bi, strict=True):
        assert inf <= d.total_bi <= sup


def test_os_reais_dos_decimos_somam_o_que_a_pof_capta() -> None:
    familias = _familias()
    d = incidencia.decimos(familias, {"A201": 10.0})
    pais = incidencia.anual_bi(familias, {"A201": 10.0})
    for b in incidencia.BLOCOS:
        assert sum(x.bi_ano[b] for x in d) == pytest.approx(pais[b])


def test_o_liquido_e_imposto_menos_o_que_se_recebe() -> None:
    familias = _familias()
    for f in familias:
        f.assistencia = 50.0 if f.renda <= 1000 else 0.0
        f.aposentadoria = 0.1 * f.renda
        f.previdencia = 0.05 * f.renda
    d = incidencia.decimos(familias, {"A201": 10.0}, patronal=0.0)
    # 1º décimo: rendas de 100 a 1.000, média 550; assistência de 50 = 9,09 % da renda.
    assert d[0].recebe["assistencia"] == pytest.approx(50 / 550 * 100)
    assert d[-1].recebe["assistencia"] == 0
    for x in d:
        assert x.liquido == pytest.approx(x.total - x.total_recebe)
        # Previdência à parte: sai a contribuição (5 %) e sai a aposentadoria (10 %).
        assert x.liquido_sem_previdencia == pytest.approx(x.liquido - 5 + 10)
    assert d[0].liquido < d[-1].liquido


def test_as_faixas_de_salario_minimo_somam_toda_a_gente() -> None:
    familias = _familias()
    faixas = incidencia.por_salario_minimo(familias, {"A201": 10.0}, salario_minimo=1000.0)
    assert len(faixas) == len(incidencia.FAIXAS_SM)
    assert sum(f.pessoas_pct for f in faixas) == pytest.approx(100)
    # Rendas de 100 a 10.000 com mínimo de 1.000: 4 abaixo de ½ (100 a 400), 5 de ½ a 1, a
    # de 10.000 na última faixa.
    assert faixas[0].pessoas == 4 and faixas[1].pessoas == 5 and faixas[-1].pessoas == 1
    bi = incidencia.anual_bi(familias, {"A201": 10.0})
    assert sum(f.total_bi for f in faixas) == pytest.approx(sum(bi[b] for b in incidencia.BLOCOS))


def test_a_faixa_do_liquido_contem_o_central() -> None:
    familias = _familias()
    for i, f in enumerate(familias):
        f.replicas = [1.0 + (i % 3) * 0.1, 1.0 - (i % 2) * 0.1, 1.0]
        f.assistencia = 30.0
    central = incidencia.decimos(familias, {"A201": 10.0})
    fx = incidencia.faixa(familias, {"A201": 10.0})
    for d, inf, sup in zip(central, fx.inferior_liquido, fx.superior_liquido, strict=True):
        assert inf <= d.liquido <= sup


def test_os_codigos_de_transferencia_nao_se_cruzam() -> None:
    """Os códigos de transferência não se cruzam e a restituição do IR não é transferência."""
    from sacibras.fontes import ibge_pof

    grupos = [ibge_pof.APOSENTADORIA, ibge_pof.ASSISTENCIA, ibge_pof.AUXILIOS]
    for i, a in enumerate(grupos):
        for b in grupos[i + 1 :]:
            assert not a & b
        assert not a & ibge_pof.RESTITUICAO_IR


def test_percentil() -> None:
    assert incidencia.percentil([1, 2, 3, 4, 5], 50) == 3
    assert incidencia.percentil([1, 2], 95) == pytest.approx(1.95)


def test_o_imposto_dos_insumos_chega_ao_preco_final() -> None:
    """Dois produtos: o insumo (10 % de imposto) entra pela metade do valor do produto final
    (sem imposto próprio). O final leva 10 % × 50 % = 5 % embutido."""
    produtos = {
        "00001": Produto("00001", "insumo", 100, 10, 0, 0),
        "00002": Produto("00002", "final", 100, 0, 0, 100),
    }
    m = Matrizes(
        producao={"00001": {"0001": 100.0, "0002": 0.0}, "00002": {"0001": 0.0, "0002": 100.0}},
        consumo_intermediario={
            "00001": {"0001": 0.0, "0002": 50.0},
            "00002": {"0001": 0.0, "0002": 0.0},
        },
        importacao={},
    )
    total = ibge_tru.com_insumos(produtos, ibge_tru.aliquotas(produtos), m)
    assert total["00001"] == pytest.approx(10.0)
    assert total["00002"] == pytest.approx(5.0)


def test_o_grupo_da_cnae() -> None:
    assert ibge_tru.grupo_de_12("19912") == "03"
    assert ibge_tru.grupo_de_12("35001") == "04"
    assert ibge_tru.grupo_de_12("61001") == "08"
    assert ibge_tru.grupo_de_12("69801") == "11"
    assert ibge_tru.grupo_de_12("85911") == "12"
    assert ibge_tru.grupo_de_12("85921") == "11"


def test_aliquota_do_grupo_pesa_pelo_consumo() -> None:
    assert aliquota_do_grupo(("a", "b"), {"a": 10, "b": 20}, {"a": 3, "b": 1}) == 12.5
    assert aliquota_do_grupo(("a", "b"), {"a": 10, "b": 20}, {}) == 15


def test_as_duas_pofs_contam_os_quadros_mensais() -> None:
    for e in EDICOES.values():
        assert set(e.mensais) == {
            "aluguel",
            "coletiva",
            "caderneta",
            "individual",
            "trabalho",
            "outros",
        }


# ------------------------------------------------------------- o resultado guardado


def _edicoes() -> list[dict[str, Any]]:
    dados = incidencia.ler()
    edicoes = dados["edicoes"]
    assert isinstance(edicoes, list)
    return edicoes


def test_o_resultado_tem_as_duas_pofs_e_os_dez_decimos() -> None:
    edicoes = _edicoes()
    assert [e["ano"] for e in edicoes] == [2024, 2017]
    for e in edicoes:
        assert len(e["decimos"]) == 10
        assert set(e["aliquotas"]) == set(GRUPOS), "o tradutor e o resultado se desencontraram"
        for d in e["decimos"]:
            assert set(d["em_renda"]) == set(incidencia.BLOCOS)
            total = sum(d["em_renda"].values())
            assert d["faixa"][0] - 0.01 <= total <= d["faixa"][1] + 0.01
            assert d["total_sem_patronal"] <= total
            reais = sum(d["bi_ano"].values())
            assert d["faixa_bi"][0] - 0.2 <= reais <= d["faixa_bi"][1] + 0.2
        # Os décimos somam o que a POF capta (a conferência), a menos do arredondamento.
        soma = sum(sum(d["bi_ano"].values()) for d in e["decimos"])
        capta = sum(c["pof"] for c in e["conferencia"].values())
        assert soma == pytest.approx(capta, rel=0.01)


def test_o_consumo_pesa_mais_embaixo_e_o_ir_em_cima() -> None:
    for e in _edicoes():
        primeiro, ultimo = e["decimos"][0], e["decimos"][-1]
        assert primeiro["em_renda"]["consumo"] > ultimo["em_renda"]["consumo"]
        assert primeiro["em_renda"]["renda"] < ultimo["em_renda"]["renda"]
        assert primeiro["renda_por_pessoa"] < ultimo["renda_por_pessoa"]


def test_a_pof_capta_boa_parte_do_imposto_que_existe() -> None:
    """A conferência contra a arrecadação: a POF de 2024-2025 capta mais da metade do
    imposto do consumo e do IR e INSS do trabalhador. O INSS do patrão fica abaixo porque a
    OCDE soma o que o governo paga como patrão aos regimes próprios."""
    conferencia = _edicoes()[0]["conferencia"]
    assert conferencia["consumo"]["capta"] > 60
    assert conferencia["renda"]["capta"] > 60


def test_a_peca_da_tela() -> None:
    cartoes, graficos, tabelas, frase = impostos._por_decimo(None)  # type: ignore[arg-type]
    (g,) = graficos
    assert g.eixo == "meses" and len(g.rotulos_x) == 10
    assert [s.id for s in g.series] == [*incidencia.BLOCOS, "total"]
    assert g.intervalos and len(g.intervalos[0].pontos) == 10
    assert g.variantes[0].rotulo.endswith("% da renda")
    assert all(v.intervalos for v in g.variantes)
    assert any(v.unidade.startswith("R$ bilhões") for v in g.variantes)
    assert len(cartoes[0].detalhe) <= 60
    assert "cálculo próprio" in g.fonte
    assert len(tabelas[0].visoes) == 2
    assert "10 %" in frase


def test_o_liquido_guardado_fecha_e_a_faixa_o_contem() -> None:
    for e in _edicoes():
        assert len(e["faixas_sm"]) == len(incidencia.FAIXAS_SM)
        assert sum(f["pessoas_pct"] for f in e["faixas_sm"]) == pytest.approx(100, abs=0.1)
        for d in [*e["decimos"], *e["faixas_sm"]]:
            imposto = sum(d["em_renda"].values())
            assert d["liquido"] == pytest.approx(imposto - sum(d["recebe"].values()), abs=0.05)
        for d in e["decimos"]:
            assert d["faixa_liquido"][0] - 0.01 <= d["liquido"] <= d["faixa_liquido"][1] + 0.01
        # Bolsa Família e BPC pesam mais embaixo.
        primeiro, ultimo = e["decimos"][0], e["decimos"][-1]
        assert primeiro["recebe"]["assistencia"] > ultimo["recebe"]["assistencia"]
    # O texto da pergunta (09/12/2026): na POF 2024-2025, os dois décimos de baixo recebem mais
    # do que pagam e os quatro de cima pagam mais, com toda a faixa do mesmo lado do zero. Na de
    # 2017-2018 não era assim: o 1º décimo pagava 5,5 % da renda a mais do que recebia.
    decimos = _edicoes()[0]["decimos"]
    assert all(d["faixa_liquido"][1] < 0 for d in decimos[:2])
    assert all(d["faixa_liquido"][0] > 0 for d in decimos[6:])


def test_a_peca_do_liquido() -> None:
    _, graficos, tabelas, frase = impostos._liquido(None)  # type: ignore[arg-type]
    g, g_sm = graficos
    assert [s.id for s in g.series] == ["imposto", *incidencia.TRANSFERENCIAS, "liquido"]
    assert g.total == "liquido" and g.intervalos
    # O que se recebe vai para baixo do zero.
    assert all(v <= 0 for s in g.series[1:-1] for _, v in s.pontos)
    assert len(g_sm.rotulos_x) == len(incidencia.FAIXAS_SM)
    assert all("% das pessoas" in r for r in g_sm.rotulos_x)
    assert any(v.id == "pessoas" for v in g_sm.variantes)
    assert len(tabelas[0].visoes) == 4
    assert "cálculo próprio" in g.fonte and "décimo" in frase
