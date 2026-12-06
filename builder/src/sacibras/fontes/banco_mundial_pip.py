"""Banco Mundial, Poverty and Inequality Platform (PIP), API `api.worldbank.org/pip/v1/pip`.

Pobreza por país e ano, na linha pedida (US$ por dia, PPC de 2021), sem chave. Com
`fill_gaps=true` a API devolve todos os anos, não só os de pesquisa, e marca cada um em
`estimate_type`: `actual` (pesquisa do ano), `projection` (interpolado ou extrapolado das
pesquisas com o crescimento das contas nacionais) e `nowcast` (estimativa do Banco Mundial para
o ano corrente). Conferido em 06/12/2026, edição 20260922: 217 países com dado nacional até
2026; em 2024, 24 de pesquisa e o resto projeção. Vale o nível `national`; só a
Argentina não tem (a pesquisa dela cobre as cidades), e para ela vale o `urban`. A China traz
também urbano e rural, que ficam de fora.
"""

from __future__ import annotations

from sacibras.rede import FonteForaDoArError, baixar_json

URL = "https://api.worldbank.org/pip/v1/pip"
PAGINA = "https://pip.worldbank.org"
VALIDADE = 7 * 24 * 3600
TIPOS = {"actual": None, "projection": "projecao", "nowcast": "nowcast"}
"""O `estimate_type` da API → o marcador do site (None é pesquisa do ano)."""

PorPais = dict[str, dict[int, tuple[float, str | None]]]
"""{ISO3: {ano: (% da população, marcador)}}."""


def ler(linhas: list[dict[str, object]]) -> PorPais:
    """O nível nacional; o urbano só para o país que não tem nacional (a Argentina)."""
    por_nivel: dict[str, PorPais] = {"national": {}, "urban": {}}
    for x in linhas:
        nivel = str(x.get("reporting_level"))
        tipo = str(x.get("estimate_type"))
        if nivel not in por_nivel or x.get("headcount") is None or tipo not in TIPOS:
            continue
        iso, ano = str(x["country_code"]), int(str(x["reporting_year"]))
        por_nivel[nivel].setdefault(iso, {})[ano] = (
            round(float(str(x["headcount"])) * 100, 3),
            TIPOS[tipo],
        )
    return {**por_nivel["urban"], **por_nivel["national"]}


def pobreza(linha: float, desde: int, ate: int) -> PorPais:
    """A parte da população abaixo de `linha` dólares por dia, de todos os países."""
    bruto = baixar_json(
        URL,
        params={
            "country": "all",
            "year": ",".join(str(a) for a in range(desde, ate + 1)),
            "povline": str(linha),
            "ppp_version": "2021",
            "fill_gaps": "true",
            "format": "json",
        },
        validade=VALIDADE,
        tempo_limite=180,
    )
    if not isinstance(bruto, list) or not bruto:
        raise FonteForaDoArError(f"PIP: sem dados para a linha de US$ {linha}")
    dados = ler(bruto)
    if not dados:
        raise FonteForaDoArError("PIP: nenhum país lido (o formato mudou?)")
    return dados
