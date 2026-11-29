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


def test_sem_pergunta_e_sem_repetido(pasta: Path) -> None:
    assert "perguntas" not in mcp.FERRAMENTAS
    painel = _texto(mcp.chamar("painel", {}))
    assert "perguntas" not in painel  # type: ignore[operator]
    (pasta / "busca.json").write_text(
        json.dumps([{"t": "IPCA", "o": "Pergunta", "h": "#pergunta/x", "p": "", "lt": ""}])
    )
    mcp._cache.clear()
    assert _texto(mcp.chamar("buscar", {"consulta": "ipca"})) == []


def test_resumo_nao_repete_numero_de_outro_assunto(pasta: Path) -> None:
    painel = json.loads((pasta / "painel.json").read_text())
    painel["secoes"].insert(
        0, {"id": "resumo", "titulo": "Resumo", "arquivo": "resumo.json", "ok": True}
    )
    (pasta / "painel.json").write_text(json.dumps(painel))
    (pasta / "resumo.json").write_text(
        json.dumps(
            {
                "id": "resumo",
                "titulo": "Resumo",
                "gerado_em": "x",
                "saiu": [{"id": "s"}],
                "cartoes": [
                    {"id": "ipca", "rotulo": "IPCA", "valor": 4.63, "unidade": "%"},
                    {"id": "so-aqui", "rotulo": "Outro", "valor": 1, "unidade": "%"},
                ],
            }
        )
    )
    mcp._cache.clear()
    r = _texto(mcp.chamar("assunto", {"id": "resumo"}))
    assert [n["id"] for n in r["numeros"]] == ["so-aqui"]  # type: ignore[index]
    assert r["numeros_no_assunto_de_origem"] == {"ipca": "inflacao"}  # type: ignore[index]
    assert r["saiu_por_ultimo"] == [{"id": "s"}]  # type: ignore[index]


@pytest.fixture
def estados_e_estatais(pasta: Path) -> Path:
    def grava(nome: str, dados: object) -> None:
        (pasta / nome).write_text(json.dumps(dados), encoding="utf-8")

    grava(
        "estados.json",
        {
            "id": "estados",
            "resumo": "r",
            "ufs": [
                {"sigla": "SP", "nome": "São Paulo", "regiao": "Sudeste"},
                {"sigla": "AC", "nome": "Acre", "regiao": "Norte"},
            ],
            "metricas": [
                {
                    "id": "desocupacao",
                    "nome": "Desocupação",
                    "unidade": "%",
                    "referencia": "3º tri/2026",
                    "fonte": "IBGE",
                    "brasil": 5.2,
                    "valores": {"SP": 6.0, "AC": 8.0},
                    "estimados": [],
                    "intervalos": {},
                    "anuais": {},
                    "periodos": [
                        {
                            "referencia": "3º tri/2026",
                            "valores": {"SP": 6.0, "AC": 8.0},
                            "brasil": 5.2,
                        },
                        {
                            "referencia": "2º tri/2026",
                            "valores": {"SP": 5.5, "AC": 7.0},
                            "brasil": 5.0,
                        },
                    ],
                }
            ],
            "capitais": {"nomes": {"SP": "São Paulo"}, "metricas": []},
        },
    )
    grava(
        "estados-contas.json",
        {
            "contas": {
                "SP": {
                    "uf": "SP",
                    "nome": "São Paulo",
                    "blocos": [{"id": "receita", "titulo": "Receita", "fatias": []}],
                    "numeros": [
                        {"id": "sp_acordo", "rotulo": "Acordo", "valor": 1},
                        {"id": "sp_investimento", "rotulo": "Investimento", "valor": 4.5},
                    ],
                    "historico": [{"id": "pessoal"}],
                    "piramide": {"grupos": ["0 a 4"]},
                }
            },
            "historico_brasil": {},
        },
    )
    cartao = {
        "rotulo": "Prejuízo",
        "valor": -3.0,
        "unidade": "R$ milhões",
        "referencia": "2024-01-01",
        "detalhe": "d",
        "anterior": None,
        "anterior_rotulo": "",
        "fonte": "Tesouro",
        "mini": [["2024-01-01", -3.0]],
    }
    ficha = {
        "id": "ac-x",
        "nome": "X (AC)",
        "nome_completo": "X",
        "setor": "Acre",
        "descricao": "Dependente",
        "cartoes": [cartao],
        "grafico": {"series": []},
        "tabela": {
            "colunas": ["2024"],
            "fonte": "Tesouro",
            "nota": "n",
            "linhas": [{"rotulo": "Lucro", "valores": [-3.0], "unidade": "R$ milhões"}],
        },
    }
    grava("estatais-estaduais.json", {"fichas": [ficha]})
    grava("estatais.json", {"fichas": []})
    mcp._cache.clear()
    return pasta


def test_estados(estados_e_estatais: Path) -> None:
    cat = _texto(mcp.chamar("estados", {}))
    assert cat["metricas"][0]["periodos"] == ["3º tri/2026", "2º tri/2026"]  # type: ignore[index]
    rank = _texto(mcp.chamar("estados", {"metrica": "desocupacao", "periodo": "2º tri"}))
    assert [x["uf"] for x in rank["ranking"]] == ["AC", "SP"]  # type: ignore[index]
    assert rank["referencia"] == "2º tri/2026"  # type: ignore[index]
    uf = _texto(mcp.chamar("estados", {"metrica": "desocupacao", "uf": "sp"}))
    assert [p["valor"] for p in uf["periodos"]] == [6.0, 5.5]  # type: ignore[index]
    assert _texto(mcp.chamar("estados", {"uf": "SP"}))["metricas"][0]["valor"] == 6.0  # type: ignore[index]
    assert mcp.chamar("estados", {"uf": "XX"})["isError"] is True
    assert mcp.chamar("estados", {"metrica": "desocupacao", "periodo": "1999"})["isError"] is True


def test_estado_contas_sem_acordo_repetido(estados_e_estatais: Path) -> None:
    r = _texto(mcp.chamar("estado_contas", {"uf": "SP"}))
    assert [n["id"] for n in r["numeros"]] == ["sp_investimento"]  # type: ignore[index]
    assert _texto(mcp.chamar("estado_contas", {"uf": "SP", "bloco": "piramide"}))["grupos"]  # type: ignore[index]
    assert mcp.chamar("estado_contas", {"uf": "SP", "bloco": "x"})["isError"] is True


def test_estatais_sem_repetir_o_grafico(estados_e_estatais: Path) -> None:
    lista = _texto(mcp.chamar("estatais", {"esfera": "estadual", "busca": "acre"}))
    assert lista["estatais"][0]["resultado"]["valor"] == -3.0  # type: ignore[index]
    ficha = _texto(mcp.chamar("estatais", {"esfera": "estadual", "id": "ac-x"}))
    assert "grafico" not in ficha and "mini" not in json.dumps(ficha)  # type: ignore[operator]
    assert ficha["ano_a_ano"]["linhas"][0]["valores"] == [-3.0]  # type: ignore[index]
    assert mcp.chamar("estatais", {"id": "nada"})["isError"] is True


def test_mundo(pasta: Path) -> None:
    def grava(nome: str, dados: object) -> None:
        (pasta / nome).write_text(json.dumps(dados), encoding="utf-8")

    longa = {
        "id": "pib",
        "nome": "PIB",
        "unidade": "%",
        "fonte": "FMI",
        "anos": [2019, 2020, 2021],
        "primeiro_ano_projetado": 2021,
        "valores": {"BRA": [1.0, -3.0, 4.0], "G001": [2.0, -3.5, 5.0]},
    }
    curta = {
        **longa,
        "anos": [2020, 2021],
        "valores": {"BRA": [-3.0, 4.0], "ARG": [-9.0, 10.0], "FRA": [-8.0, 6.0]},
    }
    grava(
        "mundo.json",
        {
            "resumo": "r",
            "edicao": "WEO",
            "ano_corrente": "2021",
            "metricas": [longa],
            "paises": [{"iso3": "BRA", "nome": "Brasil", "grupo": "america_latina"}],
            "grupos": [{"iso3": "G001", "nome": "Mundo", "membros": []}],
            "nomes": {"BRA": "Brasil", "ARG": "Argentina", "FRA": "França"},
        },
    )
    grava("mundo-paises.json", {"metricas": [curta]})
    mcp._cache.clear()
    r = _texto(mcp.chamar("mundo", {"metrica": "pib"}))
    assert r["ano"] == 2020 and r["brasil"] == {"posicao": 1, "de": 3, "valor": -3.0}  # type: ignore[index]
    assert r["grupos"] == {"Mundo": -3.5}  # type: ignore[index]
    proj = _texto(mcp.chamar("mundo", {"metrica": "pib", "ano": 2021}))
    assert proj["projecao"] is True and proj["ranking"][0]["pais"] == "Argentina"  # type: ignore[index]
    antigo = _texto(mcp.chamar("mundo", {"metrica": "pib", "ano": 2019}))
    assert [x["iso3"] for x in antigo["ranking"]] == ["BRA"]  # type: ignore[index]
    serie_ = _texto(mcp.chamar("mundo", {"metrica": "pib", "pais": "brasil"}))
    assert serie_["pontos"][0] == [2019, 1.0]  # type: ignore[index]
    assert _texto(mcp.chamar("mundo", {"metrica": "pib", "pais": "Mundo"}))["pais"] == "G001"  # type: ignore[index]
    assert mcp.chamar("mundo", {"metrica": "pib", "pais": "xyz"})["isError"] is True
    assert mcp.chamar("mundo", {"metrica": "pib", "ano": 1990})["isError"] is True
    assert _texto(mcp.chamar("mundo", {}))["metricas"][0]["anos"] == [2019, 2021]  # type: ignore[index]


def test_dado_privado_nao_sai_pelo_conector(pasta: Path) -> None:
    dados = json.loads((pasta / "inflacao.json").read_text())
    dados["graficos"][0]["sem_download"] = "Sem download: índice privado."
    (pasta / "inflacao.json").write_text(json.dumps(dados))
    mcp._cache.clear()
    r = mcp.chamar("serie", {"id": "g"})
    assert r["isError"] is True and "privado" in r["content"][0]["text"]
