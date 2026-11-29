"""O partido de cada parlamentar, das APIs abertas da Câmara e do Senado, para somar por
partido as emendas que a CGU publica só com o nome do autor (Caio, 29/11/2026: *"ache uma
fonte para ligar o valor por partido ao invés do parlamentar"*).

Conferido em 29/11/2026, sobre as emendas individuais pagas em 2025: o nome casa em 98,6 % do
valor; quase todo o resto é de suplente, escrito "FULANO (EX-PARLAMENTAR ...)", que `chave`
corta. Nas duas fontes vale o partido mais recente, não o do ano da emenda.
"""

from __future__ import annotations

import unicodedata
from typing import Any

from sacibras.rede import FonteForaDoArError, baixar_json

CAMARA = "https://dadosabertos.camara.leg.br/api/v2/deputados"
SENADO = "https://legis.senado.leg.br/dadosabertos/senador/lista/legislatura/{de}/{ate}"
FONTE = "Câmara dos Deputados e Senado Federal, dados abertos (partido de cada um)"
LEGISLATURAS = (55, 56, 57)
"""De 2015 até hoje: restos de anos anteriores ainda são pagos a quem já saiu."""
VALIDADE = 7 * 24 * 3600
SEM_PARTIDO = {"S/Partido", "S.PART.", "S/PARTIDO"}
_JSON = {"Accept": "application/json"}

Achado = tuple[int, str]
"""(legislatura mais nova, sigla)."""


def chave(nome: str) -> str:
    """O nome sem acento, ponto nem a explicação do suplente, em maiúsculas."""
    nome = nome.split(" (")[0]
    plano = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    return " ".join(plano.upper().replace(".", " ").split())


def _sigla(texto: str) -> str:
    sigla = texto.replace("*", "").strip()
    return "Sem partido" if sigla in SEM_PARTIDO else sigla


def deputados(linhas: list[dict[str, Any]], achados: dict[str, Achado]) -> None:
    """Junta as linhas da Câmara; quem trocou de partido aparece de novo, e vale a última."""
    for r in linhas:
        if r.get("siglaPartido"):
            k, leg = chave(str(r["nome"])), int(r["idLegislatura"])
            if k not in achados or leg >= achados[k][0]:
                achados[k] = (leg, _sigla(str(r["siglaPartido"])))


def _lista(x: Any) -> list[Any]:
    return x if isinstance(x, list) else [x] if x else []


def senadores(bruto: dict[str, Any], achados: dict[str, Achado]) -> None:
    """Junta os senadores; no empate de legislatura com um deputado, vale o Senado."""
    lista = bruto["ListaParlamentarLegislatura"]["Parlamentares"]["Parlamentar"]
    for p in lista:
        quem = p["IdentificacaoParlamentar"]
        sigla = quem.get("SiglaPartidoParlamentar")
        if not sigla:
            continue
        legislaturas = [
            int(parte["NumeroLegislatura"])
            for m in _lista(p.get("Mandatos", {}).get("Mandato"))
            for nome, parte in m.items()
            if nome.endswith("LegislaturaDoMandato") and parte
        ]
        leg = min(max(legislaturas, default=0), LEGISLATURAS[-1])
        k = chave(str(quem["NomeParlamentar"]))
        if k not in achados or leg >= achados[k][0]:
            achados[k] = (leg, _sigla(str(sigla)))


def partidos() -> dict[str, str]:
    """{`chave` do nome: sigla do partido}."""
    achados: dict[str, Achado] = {}
    for legislatura in LEGISLATURAS:
        url: str | None = f"{CAMARA}?idLegislatura={legislatura}&itens=1000"
        paginas = 0
        while url and paginas < 20:
            bruto = baixar_json(url, cabecalhos=_JSON, validade=VALIDADE)
            deputados(bruto["dados"], achados)
            url = next((x["href"] for x in bruto["links"] if x["rel"] == "next"), None)
            paginas += 1
    url_senado = SENADO.format(de=LEGISLATURAS[0], ate=LEGISLATURAS[-1])
    senadores(baixar_json(url_senado, cabecalhos=_JSON, validade=VALIDADE), achados)
    if len(achados) < 600:
        raise FonteForaDoArError(f"Câmara e Senado: só {len(achados)} parlamentares")
    return {k: sigla for k, (_, sigla) in achados.items()}
