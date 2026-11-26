"""Tarifa zero: a conta de primeira ordem fecha com o que foi lido nos balanços."""

import pytest

from sacibras import relatorios
from sacibras.secoes import tarifa_zero


def test_o_passageiro_e_o_estado_fecham_com_o_balanco() -> None:
    # Metrô 2025: receita tarifária 1.967,6 = passageiro + apoio a PPP (sem breakage).
    assert tarifa_zero.metro_passageiro(2025) == pytest.approx(971.5, abs=0.1)
    assert tarifa_zero.metro_estado(2025) == pytest.approx(1_601.9, abs=0.1)
    # 2024 tira também o crédito vendido e não usado.
    assert tarifa_zero.metro_passageiro(2024) == pytest.approx(926.1, abs=0.1)
    # CPTM 2024: a recomposição sai da receita de transporte e entra no que o estado paga.
    assert tarifa_zero.cptm_passageiro(2024) == pytest.approx(926.4, abs=0.1)
    assert tarifa_zero.cptm_estado(2024) == pytest.approx(1_542.1, abs=0.1)


def test_de_graca_e_a_soma_e_o_sabado_e_uma_parte() -> None:
    _, graficos, tabelas, _ = tarifa_zero.pecas(None)  # type: ignore[arg-type]
    assert [g.id for g in graficos] == ["tarifa-sp", "tarifa-trilhos"]
    hoje = next(t for t in tabelas if t.id == "tarifa-zero-sp")
    for linha in hoje.linhas:
        passageiro, governo, de_graca, sabado = linha.valores
        assert passageiro is not None and governo is not None and de_graca is not None
        assert de_graca == pytest.approx(passageiro + governo, abs=0.02)
        assert sabado is None or 0 < sabado < passageiro
    onibus = relatorios.TARIFA_SP_ONIBUS[2025]
    assert hoje.linhas[0].valores[2] == pytest.approx(onibus.passagem + onibus.subsidio, abs=0.01)
    assert sum(relatorios.TARIFA_SP_QUEM_PAGA.values()) == pytest.approx(100, abs=0.01)


def test_as_cidades_em_proporcao_da_receita() -> None:
    _, _, tabelas, _ = tarifa_zero.pecas(None)  # type: ignore[arg-type]
    cidades = next(t for t in tabelas if t.id == "tarifa-zero-cidades")

    def pct(texto: str) -> float:
        return float(texto.replace(".", "").replace(",", "."))

    parte = [pct(li.textos[2]) for li in cidades.linhas if li.grupo == "De graça todo dia"]
    assert parte == sorted(parte, reverse=True)  # do maior para o menor
    assert all(0.5 < p < 5 for p in parte)
    sp = [li for li in cidades.linhas if li.grupo == "São Paulo"]
    assert len(sp) == 2 and pct(sp[0].textos[2]) < pct(sp[1].textos[2])  # de graça pesa mais
    assert sp[0].textos == ["6.688,0", "562", "6,8"]
