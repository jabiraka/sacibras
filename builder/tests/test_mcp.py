"""O conector MCP: protocolo e ferramentas, sobre uma pasta de JSONs pequena (sem rede)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from sacibras import mcp


@pytest.fixture
def pasta(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    def grava(nome: str, dados: object) -> None:
        (tmp_path / nome).write_text(json.dumps(dados), encoding="utf-8")

    grava(
        "painel.json",
        {
            "gerado_em": "2026-11-29T00:00:00Z",
            "secoes": [
                {
                    "id": "inflacao",
                    "titulo": "Inflação",
                    "arquivo": "inflacao.json",
                    "subcategorias": [],
                    "resumo": "IPCA 4,6 %",
                    "ok": True,
                    "mantidos": [],
                }
            ],
            "perguntas": [],
            "antigos": {"precos": "inflacao"},
            "fontes": [],
        },
    )
    grava(
        "inflacao.json",
        {
            "id": "inflacao",
            "titulo": "Inflação",
            "cartoes": [
                {
                    "id": "ipca",
                    "rotulo": "IPCA",
                    "valor": 4.63,
                    "unidade": "%",
                    "referencia": "2026-10-01",
                    "fonte": "IBGE",
                    "mini": [["2026-09-01", 4.5]],
                }
            ],
            "graficos": [
                {
                    "id": "g",
                    "titulo": "IPCA",
                    "unidade": "%",
                    "periodicidade": "M",
                    "fonte": "IBGE",
                    "series": [
                        {
                            "id": "a",
                            "nome": "IPCA",
                            "pontos": [
                                ["2026-08-01", 4.0],
                                ["2026-09-01", 4.5],
                                ["2026-10-01", 4.6],
                            ],
                        }
                    ],
                    "alternativas": [
                        {
                            "id": "g2",
                            "titulo": "Outro",
                            "unidade": "%",
                            "periodicidade": "M",
                            "fonte": "IBGE",
                            "series": [],
                        }
                    ],
                }
            ],
            "tabelas": [],
            "gerado_em": "2026-11-29T00:00:00Z",
        },
    )
    grava(
        "busca.json",
        [
            {
                "t": "IPCA em 12 meses",
                "o": "Inflação",
                "h": "#inflacao",
                "p": "carestia precos",
                "lt": "",
            }
        ],
    )
    grava(
        "glossario.json",
        [
            {
                "id": "ipca",
                "nome": "IPCA",
                "definicao": "Inflação oficial.",
                "formas": ["IPCA"],
                "elo": "#inflacao",
            }
        ],
    )
    grava("perguntas.json", {"perguntas": []})
    monkeypatch.setenv("SB_DADOS", str(tmp_path))
    mcp._cache.clear()
    return tmp_path


def _texto(r: dict) -> object:
    return json.loads(r["content"][0]["text"])


def test_protocolo(pasta: Path) -> None:
    ini = mcp.responder({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert ini and ini["result"]["serverInfo"]["name"] == "sacibras"
    assert mcp.responder({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None
    lista = mcp.responder({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert lista and {t["name"] for t in lista["result"]["tools"]} == set(mcp.FERRAMENTAS)
    assert mcp.responder({"jsonrpc": "2.0", "id": 3, "method": "x"})["error"]["code"] == -32601  # type: ignore[index]


def test_buscar_sem_acento_e_por_sinonimo(pasta: Path) -> None:
    achado = _texto(mcp.chamar("buscar", {"consulta": "carestía"}))
    assert achado[0]["titulo"] == "IPCA em 12 meses"  # type: ignore[index]


def test_assunto_e_antigo(pasta: Path) -> None:
    r = _texto(mcp.chamar("assunto", {"id": "precos"}))
    assert r["numeros"][0]["valor"] == 4.63  # type: ignore[index]
    assert [g["id"] for g in r["graficos"]] == ["g", "g2"]  # type: ignore[index]


def test_serie_recorta(pasta: Path) -> None:
    r = _texto(mcp.chamar("serie", {"id": "g", "ultimos": 2}))
    assert [p[0] for p in r["series"][0]["pontos"]] == ["2026-09-01", "2026-10-01"]  # type: ignore[index]
    r = _texto(mcp.chamar("serie", {"id": "g2"}))  # alternativa também se acha
    assert r["id"] == "g2"  # type: ignore[index]


def test_erro_volta_como_resultado(pasta: Path) -> None:
    r = mcp.chamar("serie", {"id": "nao-existe"})
    assert r["isError"] is True
    assert mcp.chamar("assunto", {"id": "zzz"})["isError"] is True


def test_glossario(pasta: Path) -> None:
    assert _texto(mcp.chamar("glossario", {"termo": "ipca"}))[0]["definicao"] == "Inflação oficial."  # type: ignore[index]
