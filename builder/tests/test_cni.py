import io
from datetime import date, datetime

import openpyxl  # type: ignore[import-untyped]
import pytest

from sacibras.fontes import cni
from sacibras.rede import FonteForaDoArError


def _planilha(linhas: list[list[object]]) -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    for _ in range(5):
        ws.append([None, None])
    ws.append(["Variável", "Grupo", datetime(2026, 9, 1), datetime(2026, 10, 1), None])
    for linha in linhas:
        ws.append(linha)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def test_le_o_indice_e_os_dois_componentes_ignorando_os_subgrupos() -> None:
    conteudo = _planilha(
        [
            ["ICEI - Índice de Confiança do Empresário Industrial", "Total", 47.0, 46.2, None],
            ["Condições atuais", "Total", 41.0, 40.0, None],
            ["Condições atuais", "Economia brasileira", 30.0, 33.3, None],
            ["Expectativas", "Total", 50.0, 49.3, None],
            ["Expectativas", "Empresa", 52.0, 52.3, None],
        ]
    )
    s = cni.ler(conteudo)
    assert s["icei"] == [(date(2026, 9, 1), 47.0), (date(2026, 10, 1), 46.2)]
    assert s["atuais"][-1] == (date(2026, 10, 1), 40.0)
    assert s["expectativas"][-1] == (date(2026, 10, 1), 49.3)


def test_planilha_sem_a_linha_do_indice_avisa() -> None:
    with pytest.raises(FonteForaDoArError, match="não traz"):
        cni.ler(_planilha([["Condições atuais", "Total", 41.0, 40.0, None]]))


def test_acha_o_link_da_planilha_na_pagina() -> None:
    html = (
        '<a href="https://static.portaldaindustria.com.br/x/indicedeconfiancadoempresario'
        'industrial_serierecente_novembro2026.xlsx">Série</a>'
    )
    assert cni.link_da_planilha(html).endswith("serierecente_novembro2026.xlsx")
    with pytest.raises(FonteForaDoArError):
        cni.link_da_planilha("<html></html>")
