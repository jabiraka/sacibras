"""CNI (Confederação Nacional da Indústria): o ICEI, Índice de Confiança do Empresário Industrial.

A página do índice (`portaldaindustria.com.br/estatisticas/icei-…`) traz a "Série Recente" em
XLSX, uma linha por variável e grupo e uma coluna por mês, desde jan/2010 (conferido em
03/12/2026: a edição de nov/2026 vai de jan/2010 a nov/2026). O nome do arquivo leva o mês da
edição, então o builder acha o link na página. Pesquisa mensal com ~1,3 mil empresas; índice de 0
a 100, e acima de 50 é confiança (metodologia da CNI, PDF na mesma página).

Licença: a CNI não publica termo de uso dos dados (ver `licencas.CNI`); o Caio autorizou mostrar,
com a fonte (03/12/2026).
"""

from __future__ import annotations

import io
import re
import unicodedata
from datetime import date, datetime

import openpyxl  # type: ignore[import-untyped]

from sacibras.rede import FonteForaDoArError, baixar
from sacibras.tipos import Ponto

PAGINA = "https://www.portaldaindustria.com.br/estatisticas/icei-indice-de-confianca-do-empresario-industrial/"
FONTE = "CNI, Índice de Confiança do Empresário Industrial (ICEI)"
VALIDADE = 24 * 3600

_PLANILHA = re.compile(
    r'href="([^"]*indicedeconfiancadoempresarioindustrial_serierecente[^"]*?\.xlsx)"'
)

LINHAS = {
    ("icei", "total"): "icei",
    ("condicoes atuais", "total"): "atuais",
    ("expectativas", "total"): "expectativas",
}
"""(variável, grupo) normalizados da planilha -> nome da série devolvida."""


def _normal(texto: object) -> str:
    sem = unicodedata.normalize("NFD", str(texto or ""))
    return "".join(c for c in sem if not unicodedata.combining(c)).strip().lower()


def link_da_planilha(html: str) -> str:
    achados = _PLANILHA.findall(html)
    if not achados:
        raise FonteForaDoArError("CNI: a página do ICEI não traz mais o link da série recente")
    return str(achados[0])


def ler(conteudo: bytes) -> dict[str, list[Ponto]]:
    """{"icei", "atuais", "expectativas"}: o índice total e os dois componentes, por mês."""
    folha = openpyxl.load_workbook(io.BytesIO(conteudo), data_only=True).active
    linhas = list(folha.iter_rows(values_only=True))
    topo = next(
        (i for i, linha in enumerate(linhas) if linha and _normal(linha[0]) == "variavel"), None
    )
    if topo is None:
        raise FonteForaDoArError("CNI: a planilha do ICEI mudou (sem a linha 'Variável')")
    meses = linhas[topo][2:]
    saida: dict[str, list[Ponto]] = {}
    for linha in linhas[topo + 1 :]:
        variavel = _normal(linha[0])
        variavel = "icei" if variavel.startswith("icei") else variavel
        nome = LINHAS.get((variavel, _normal(linha[1])))
        if nome is None or nome in saida:
            continue
        saida[nome] = [
            (date(mes.year, mes.month, 1), float(valor))
            for mes, valor in zip(meses, linha[2:], strict=False)
            if isinstance(mes, datetime) and isinstance(valor, int | float)
        ]
    faltam = [n for n in LINHAS.values() if not saida.get(n)]
    if faltam:
        raise FonteForaDoArError(f"CNI: a planilha do ICEI não traz {', '.join(faltam)}")
    return saida


def icei() -> dict[str, list[Ponto]]:
    """O ICEI, com os componentes, da edição mais nova."""
    html = baixar(PAGINA, validade=VALIDADE, tempo_limite=60).decode("utf-8", "replace")
    url = link_da_planilha(html)
    return ler(baixar(url, validade=VALIDADE, tempo_limite=120))
