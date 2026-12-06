"""PNUD, Relatório de Desenvolvimento Humano: IDH e IDH ajustado à desigualdade de 206 países e
territórios, ano a ano desde 1990.

Licença CC BY 3.0 IGO (lida em 06/12/2026; `licencas.PNUD`): pode mostrar e baixar, com crédito,
elo da licença e aviso de mudança. O PNUD recalcula a série inteira a cada edição (o IDH de
2023 do Brasil foi 0,786 na edição 2025 e 0,793 na 2026), então os anos de uma edição nunca se
misturam com os de outra: o arquivo é um só. Conferido em 06/12/2026: edição 2026, 1990 a 2025,
em `hdr.undp.org/data-center/documentation-and-downloads`. Edição nova: trocar `EDICAO`.
"""

from __future__ import annotations

import csv
import io
from functools import cache

from sacibras.rede import FonteForaDoArError, baixar

EDICAO = 2026
URL = (
    f"https://hdr.undp.org/sites/default/files/{EDICAO}_HDR/"
    f"HDR{str(EDICAO)[2:]}_Composite_indices_complete_time_series.csv"
)
PAGINA = "https://hdr.undp.org/data-center/documentation-and-downloads"
FONTE = f"PNUD, Relatório de Desenvolvimento Humano {EDICAO} (licença CC BY 3.0 IGO)"
CAMPOS = ("hdi", "ihdi")
"""IDH e IDH ajustado à desigualdade."""

PorPais = dict[str, dict[str, dict[int, float]]]
"""{ISO3: {campo: {ano: valor}}}; célula vazia não entra."""


def ler(texto: str) -> PorPais:
    leitor = csv.DictReader(io.StringIO(texto))
    colunas = leitor.fieldnames or []
    if "iso3" not in colunas or not any(c.startswith("hdi_") for c in colunas):
        raise FonteForaDoArError("PNUD: o CSV mudou de formato (sem iso3 ou hdi_<ano>)")
    saida: PorPais = {}
    for linha in leitor:
        iso = (linha.get("iso3") or "").strip()
        if len(iso) != 3:  # as linhas de grupos (ZZ…) vêm com código maior ou vazio
            continue
        for campo in CAMPOS:
            for coluna in colunas:
                prefixo, _, ano = coluna.rpartition("_")
                if prefixo != campo or not ano.isdigit() or not linha[coluna].strip():
                    continue
                saida.setdefault(iso, {}).setdefault(campo, {})[int(ano)] = float(linha[coluna])
    if not saida:
        raise FonteForaDoArError("PNUD: nenhum país lido")
    return saida


@cache
def dados() -> PorPais:
    corpo = baixar(URL, validade=30 * 24 * 3600, tempo_limite=180)
    return ler(corpo.decode("utf-8-sig", errors="replace"))
