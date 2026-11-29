"""Emendas parlamentares: a leitura do zip da CGU, o partido por nome e as peças."""

from __future__ import annotations

import io
import zipfile
from datetime import date

import pytest

from sacibras.fontes import cgu_emendas, parlamentares
from sacibras.secoes import emendas

CADA = "Emenda Individual - Transferências com Finalidade Definida"
PIX = "Emenda Individual - Transferências Especiais"
FAVORECIDO = [
    ("Tipo de Emenda", "Ano/Mês", "Nome do Autor da Emenda", "Natureza Jurídica",
     "UF Favorecido", "Valor Recebido"),
    (CADA, "202503", "JOÃO DA SILVA", "Município", "AC", "1000000,50"),
    (PIX, "202504", "MARIA (EX-PARLAMENTAR JOSE)", "Sociedade Empresária Limitada", "AC",
     "2000000,00"),
    ("Emenda de Bancada", "202601", "BANCADA", "Estado ou Distrito Federal", "AC", "5,00"),
]  # fmt: skip
PRINCIPAL = [
    ("Ano da Emenda", "Tipo de Emenda", "Nome Função", "Valor Empenhado"),
    ("2025", CADA, "Saúde", "300,00"),
    ("2025", PIX, "Encargos especiais", "100,00"),
]


def _zip() -> bytes:
    saida = io.BytesIO()
    with zipfile.ZipFile(saida, "w") as z:
        for nome, linhas in (
            (cgu_emendas.POR_FAVORECIDO, FAVORECIDO),
            (cgu_emendas.PRINCIPAL, PRINCIPAL),
        ):
            texto = "".join(";".join(f'"{c}"' for c in linha) + "\r\n" for linha in linhas)
            z.writestr(nome, texto.encode("cp1252"))
    return saida.getvalue()


def test_le_o_zip() -> None:
    e = cgu_emendas.ler_zip(_zip())
    assert e.ultimo_mes == date(2026, 1, 1)
    assert e.pago["individual"][date(2025, 3, 1)] == pytest.approx(1_000_000.5)
    assert e.por_autor[2025]["JOÃO DA SILVA"] == pytest.approx(1_000_000.5)
    # Empresa não conta no estado.
    assert e.publico_por_uf[2025] == {"AC": pytest.approx(1_000_000.5)}
    assert e.por_funcao[2025] == {"Saúde": 300.0, cgu_emendas.SEM_AREA: 100.0}


def test_o_nome_casa_sem_acento_e_sem_a_explicacao_do_suplente() -> None:
    assert parlamentares.chave("João da Silva") == "JOAO DA SILVA"
    assert parlamentares.chave("MARIA (EX-PARLAMENTAR JOSE)") == "MARIA"
    achados: dict[str, tuple[int, str]] = {}
    parlamentares.deputados(
        [
            {"nome": "João", "siglaPartido": "PSL", "idLegislatura": 56},
            {"nome": "João", "siglaPartido": "PP**", "idLegislatura": 56},
        ],
        achados,
    )
    assert achados["JOAO"] == (56, "PP")


def test_soma_por_partido_e_recusa_se_muito_fica_sem() -> None:
    e = cgu_emendas.ler_zip(_zip())
    partidos = {"JOAO DA SILVA": "AAA", "MARIA": "BBB"}
    # Os valores do teste são pequenos: os dois partidos caem em "Outros".
    t = emendas.por_partido(e, partidos, parlamentares.chave)
    assert [linha.rotulo for linha in t.linhas] == [emendas.OUTROS]
    assert t.linhas[0].valores[:2] == [3, 2]
    with pytest.raises(ValueError, match="sem partido"):
        emendas.por_partido(e, {}, parlamentares.chave)


def test_pecas_do_ultimo_ano_inteiro() -> None:
    e = cgu_emendas.ler_zip(_zip())
    ipca = [(date(2025, m, 1), 0.0) for m in range(1, 13)]
    graficos, tabelas = emendas.pecas(e, ipca, None, {"AC": 1000.0}, "IPCA")
    assert [g.id for g in graficos] == ["emendas-por-tipo", "emendas-por-funcao"]
    por_estado = next(t for t in tabelas if t.id == "emendas-por-estado")
    assert por_estado.linhas[0].valores[0] == 1000
