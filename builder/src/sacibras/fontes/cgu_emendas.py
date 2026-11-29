"""Emendas parlamentares (Portal da Transparência, CGU), do download aberto, sem chave.

Um zip só, com 2014 até hoje, refeito pela CGU quase todo dia (conferido em 29/11/2026: zip de
47 MB, gerado em 26/11/2026). CSVs com `;`, vírgula decimal, cp1252. Usamos dois:

- `EmendasParlamentares_PorFavorecido.csv`: o que cada favorecido recebeu, **por mês do
  pagamento** (`Ano/Mês`). É o caixa: dá o pago no ano, por tipo, por autor e por UF de quem
  recebeu. Começa de fato em 2016 (2014 e 2015 vêm quase vazios).
- `EmendasParlamentares.csv`: uma linha por emenda e localidade, pelo **ano da emenda**, com a
  função. Dá o empenhado por área.

Conferência (29/11/2026): somando todos os anos, o pago por favorecido (R$ 285 bi) fica 3 %
abaixo do "pago + restos a pagar pagos" do arquivo principal (R$ 294 bi). Falta conferir
contra o SIGA Brasil.

O que o arquivo não traz: partido nem UF do autor, nem a sigla RP.
"""

from __future__ import annotations

import csv
import io
import zipfile
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date

from sacibras.rede import FonteForaDoArError, baixar

URL = (
    "https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/"
    "emendas-parlamentares/EmendasParlamentares.zip"
)
FONTE = "CGU, Portal da Transparência, emendas parlamentares"
VALIDADE = 24 * 3600
POR_FAVORECIDO = "EmendasParlamentares_PorFavorecido.csv"
PRINCIPAL = "EmendasParlamentares.csv"

INDIVIDUAL, PIX, BANCADA, COMISSAO, RELATOR = (
    "individual",
    "pix",
    "bancada",
    "comissao",
    "relator",
)
TIPOS = {
    "Emenda Individual - Transferências com Finalidade Definida": INDIVIDUAL,
    "Emenda Individual - Transferências Especiais": PIX,
    "Emenda de Bancada": BANCADA,
    "Emenda de Comissão": COMISSAO,
    "Emenda de Relator": RELATOR,
}
SEM_AREA = "Transferência especial (sem área definida)"
"""A emenda Pix cai no orçamento como "Encargos especiais": sai com o nome do que é."""


@dataclass
class Emendas:
    ultimo_mes: date
    pago: dict[str, dict[date, float]]
    """{tipo: {mês: R$ recebidos}}."""
    por_autor: dict[int, dict[str, float]]
    """{ano do pagamento: {nome: R$}}, só emendas individuais (as duas formas)."""
    publico_por_uf: dict[int, dict[str, float]]
    """{ano do pagamento: {UF: R$}}, só prefeituras, governos estaduais e fundos deles."""
    por_funcao: dict[int, dict[str, float]]
    """{ano da emenda: {função: R$ empenhados}}."""


def _numero(texto: str) -> float:
    texto = texto.strip()
    return float(texto.replace(".", "").replace(",", ".")) if texto else 0.0


def _linhas(zip_: zipfile.ZipFile, nome: str, colunas: set[str]) -> Iterator[dict[str, str]]:
    if nome not in zip_.namelist():
        raise FonteForaDoArError(f"CGU, emendas: sem o arquivo {nome}")
    with zip_.open(nome) as bruto:
        leitor = csv.DictReader(
            io.TextIOWrapper(bruto, encoding="cp1252", newline=""), delimiter=";"
        )
        faltam = colunas - set(leitor.fieldnames or [])
        if faltam:
            raise FonteForaDoArError(f"CGU, {nome}: sem as colunas {sorted(faltam)}")
        yield from leitor


def publico_local(natureza: str) -> bool:
    """Prefeitura, governo estadual (ou do DF) e os fundos, órgãos e autarquias deles."""
    return natureza == "Município" or any(
        p in natureza for p in ("Municipal", "Estadual", "Estado ou Distrito Federal")
    )


def ler_zip(conteudo: bytes) -> Emendas:
    pago: dict[str, dict[date, float]] = defaultdict(lambda: defaultdict(float))
    autor: dict[int, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    uf: dict[int, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    funcao: dict[int, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    ultimo = date(1900, 1, 1)
    with zipfile.ZipFile(io.BytesIO(conteudo)) as z:
        colunas = {
            "Tipo de Emenda",
            "Ano/Mês",
            "Nome do Autor da Emenda",
            "Natureza Jurídica",
            "UF Favorecido",
            "Valor Recebido",
        }
        for linha in _linhas(z, POR_FAVORECIDO, colunas):
            tipo = TIPOS.get(linha["Tipo de Emenda"].strip())
            if tipo is None:
                raise FonteForaDoArError(f"CGU, emendas: tipo novo {linha['Tipo de Emenda']!r}")
            am = linha["Ano/Mês"].strip()
            mes = date(int(am[:4]), int(am[4:6]), 1)
            valor = _numero(linha["Valor Recebido"])
            ultimo = max(ultimo, mes)
            pago[tipo][mes] += valor
            if tipo in (INDIVIDUAL, PIX):
                autor[mes.year][linha["Nome do Autor da Emenda"].strip()] += valor
            sigla = linha["UF Favorecido"].strip()
            if len(sigla) == 2 and sigla.isalpha() and publico_local(linha["Natureza Jurídica"]):
                uf[mes.year][sigla] += valor
        colunas = {"Ano da Emenda", "Tipo de Emenda", "Nome Função", "Valor Empenhado"}
        for linha in _linhas(z, PRINCIPAL, colunas):
            nome = linha["Nome Função"].strip()
            if TIPOS.get(linha["Tipo de Emenda"].strip()) == PIX:
                nome = SEM_AREA
            funcao[int(linha["Ano da Emenda"])][nome] += _numero(linha["Valor Empenhado"])
    if not pago:
        raise FonteForaDoArError("CGU, emendas: arquivo sem pagamentos")
    return Emendas(
        ultimo_mes=ultimo,
        pago={t: dict(m) for t, m in pago.items()},
        por_autor={a: dict(v) for a, v in autor.items()},
        publico_por_uf={a: dict(v) for a, v in uf.items()},
        por_funcao={a: dict(v) for a, v in funcao.items()},
    )


def ler() -> Emendas:
    return ler_zip(baixar(URL, validade=VALIDADE, tempo_limite=600))
