"""Execução orçamentária e financeira da dívida pública federal, por natureza da despesa.

Tesouro Transparente (CKAN), conjunto `execucao-orcamentaria-e-financeira-da-divida-publica-
federal-por-nd`. CSV de ~100 KB, `;` e vírgula decimal, uma linha por natureza de despesa e
exercício, uma coluna por mês, em R$. Atualização semestral (a de 10/08/2026 chega a maio).
O endereço do arquivo muda a cada edição (o nome traz o período), então se acha pelo CKAN.

Interessa a separação que o orçamento faz entre o que é **juro** (grupo 2, "Juros e
encargos da dívida") e o que é **principal** (grupo 6, "Amortização/refinanciamento"). O
principal inclui a **correção monetária e cambial** dos títulos e o que se **rola** com
título novo: nada disso é juro pago em caixa, mas o juro "por competência" do Banco Central
(NFSP) conta a correção toda. Lido em 09/12/2026.

Armadilhas do arquivo, tratadas aqui:
- a codificação é Windows-1252 e o texto vem com caixa e acento diferentes de um ano para
  outro ("MERCADO"/"Mercado", "DÍVIDA"/"DIVIDA"), então tudo se compara normalizado;
- a correção monetária só vem separada do principal de 2014 em diante (antes ela vai dentro
  do "principal corrigido"), e a tela só a usa dali;
- a "cobertura do resultado negativo do Banco Central" (LRF, art. 7º, § 1º) entra nos dois
  grupos, mas não é juro da dívida: fica de fora;
- o último mês com dado costuma vir incompleto: sai.
"""

from __future__ import annotations

import csv
import io
import unicodedata
from collections import defaultdict
from datetime import date

from sacibras.rede import FonteForaDoArError, baixar, baixar_json
from sacibras.tipos import Ponto

CKAN = "https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show"
CONJUNTO = "execucao-orcamentaria-e-financeira-da-divida-publica-federal-por-nd"
PAGINA = f"https://www.tesourotransparente.gov.br/ckan/dataset/{CONJUNTO}"
FONTE = (
    "Tesouro Nacional, Execução orçamentária e financeira da dívida pública federal por "
    "natureza da despesa"
)

MESES = [
    "janeiro",
    "fevereiro",
    "marco",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
]

CATEGORIAS = ("juros", "correcao", "rolado", "resgatado")
"""juros: grupo 2. correcao: correção monetária e cambial paga junto do principal. rolado: o
principal refinanciado com título novo. resgatado: o resto do principal (resgate e amortização)."""

PRIMEIRO_ANO_DA_CORRECAO = 2014


class ArquivoMudouError(FonteForaDoArError):
    """O CSV do Tesouro não tem mais as colunas ou os grupos que esta leitura espera."""


def _normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sem_acento if not unicodedata.combining(c)).strip().lower()


def _numero(texto: str) -> float:
    texto = texto.strip()
    if texto in ("", "-"):
        return 0.0
    return float(texto.replace(".", "").replace(",", "."))


def _categoria(movimentacao: str, natureza: str) -> str | None:
    """A categoria da linha, ou None se ela não entra (a cobertura do resultado do BC)."""
    nome = _normalizar(natureza)
    if "cobertura do resultado negativo" in nome:
        return None
    if "juros" in _normalizar(movimentacao):
        return "juros"
    if "atualiz" in nome or "cor.monet" in nome or "variacao cambial" in nome:
        return "correcao"
    if "refinanci" in nome:
        return "rolado"
    return "resgatado"


def ler(conteudo: bytes) -> dict[str, list[Ponto]]:
    """{categoria: [(1º dia do mês, R$ milhões)]}, só os meses completos.

    A correção só entra de 2014 em diante. O último mês com juros é descartado (incompleto)."""
    linhas = list(csv.reader(io.StringIO(conteudo.decode("cp1252")), delimiter=";"))
    if not linhas:
        raise ArquivoMudouError("execução da dívida: arquivo vazio")
    cabecalho = [_normalizar(c) for c in linhas[0]]
    try:
        i_ano = cabecalho.index("exercicio")
        i_mov = cabecalho.index("movimentacao financeira")
        i_nome = cabecalho.index("natureza despesa detalhada nome")
        i_meses = [cabecalho.index(m) for m in MESES]
    except ValueError as erro:
        raise ArquivoMudouError(f"execução da dívida: coluna que sumiu ({erro})") from erro

    soma: dict[str, dict[date, float]] = {c: defaultdict(float) for c in CATEGORIAS}
    for linha in linhas[1:]:
        if len(linha) <= max(i_meses) or not linha[i_ano].strip().isdigit():
            continue
        ano = int(linha[i_ano])
        categoria = _categoria(linha[i_mov], linha[i_nome])
        if categoria is None or (categoria == "correcao" and ano < PRIMEIRO_ANO_DA_CORRECAO):
            continue
        for mes, i in enumerate(i_meses, start=1):
            soma[categoria][date(ano, mes, 1)] += _numero(linha[i]) / 1e6

    juros = soma["juros"]
    com_juros = [d for d in sorted(juros) if juros[d] > 0]
    if not com_juros:
        raise ArquivoMudouError("execução da dívida: nenhum mês com juros")
    ultimo = com_juros[-1]  # incompleto: sai
    saida: dict[str, list[Ponto]] = {}
    for categoria, meses in soma.items():
        inicio = date(PRIMEIRO_ANO_DA_CORRECAO, 1, 1) if categoria == "correcao" else min(meses)
        saida[categoria] = [(d, v) for d, v in sorted(meses.items()) if inicio <= d < ultimo]
    return saida


def endereco_do_csv() -> str:
    """O CSV da edição mais nova, pelo CKAN."""
    dados = baixar_json(CKAN, params={"id": CONJUNTO}, validade=6 * 3600, tempo_limite=180)
    candidatos = [
        r for r in dados["result"]["resources"] if str(r.get("format", "")).lower() == "csv"
    ]
    if not candidatos:
        raise FonteForaDoArError(f"execução da dívida: nenhum CSV em {CONJUNTO}")
    mais_novo = max(candidatos, key=lambda r: str(r.get("last_modified") or r.get("created") or ""))
    return str(mais_novo["url"])


def serie_historica() -> dict[str, list[Ponto]]:
    return ler(baixar(endereco_do_csv(), validade=24 * 3600, tempo_limite=180))


# --------------------------------------------------------------- com que dinheiro se pagou
#
# Conjunto irmão, por fonte de recursos: o mesmo pagamento, com a fonte que o Tesouro carimbou
# (anual, "Saldo Atual" do exercício, em R$). Lido em 09/12/2026. Fontes de títulos novos:
# "títulos de responsabilidade do TN" (até 2022), "refinanciamento da dívida pública federal" e
# "demais aplicações de recursos de títulos do TN" (de 2023). As outras: o resultado do Banco
# Central, retorno de empréstimos e, de 2023, a fonte 1400 ("pagamento da dívida pública
# mobiliária federal"). A 1400 não é de títulos novos (esses são as 443 e 444); pelo nome, que
# repete o da Lei 13.820/2019 (o resultado positivo do BC vai "exclusivamente ao pagamento da
# DPMF"), e por aparecer em 2023, quando some a fonte 52 "resultado do Banco Central", o mais
# provável é que seja o lucro do BC; a alternativa é o superávit de fundos vinculado à dívida
# (a família 400 se lista sob "recursos vinculados à amortização e ao serviço da dívida").
# Nos dois casos fica do lado de fora dos títulos. Investigado em 09/12/2026.
CONJUNTO_FONTE = "execucao-orcamentaria-e-financeira-da-divida-publica-federal-por-fonte"
FONTE_POR_FONTE = (
    "Tesouro Nacional, Execução orçamentária e financeira da dívida pública federal por fonte "
    "de recursos"
)


def _de_titulos(fonte: str) -> bool:
    nome = _normalizar(fonte)
    return "tit" in nome or "refinanc" in nome


def ler_por_fonte(conteudo: bytes) -> dict[int, tuple[float, float]]:
    """{ano: (juros + correção pagos, dos quais com dinheiro de títulos novos)}, R$ milhões.

    Sem o principal (o resto do grupo 6) e sem a cobertura do resultado do BC."""
    linhas = list(csv.reader(io.StringIO(conteudo.decode("cp1252")), delimiter=";"))
    if not linhas:
        raise ArquivoMudouError("execução da dívida por fonte: arquivo vazio")
    cabecalho = [_normalizar(c) for c in linhas[0]]
    try:
        i_ano = cabecalho.index("exercicio")
        i_mov = cabecalho.index("movimentacao financeira")
        i_nome = cabecalho.index("natureza despesa detalhada nome")
        i_fonte = cabecalho.index("fonte recursos nome")
        i_valor = cabecalho.index("saldo atual")
    except ValueError as erro:
        raise ArquivoMudouError(f"execução por fonte: coluna que sumiu ({erro})") from erro
    soma: dict[int, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for linha in linhas[1:]:
        if len(linha) <= i_valor or not linha[i_ano].strip().isdigit():
            continue
        ano = int(linha[i_ano])
        categoria = _categoria(linha[i_mov], linha[i_nome])
        if categoria not in ("juros", "correcao") or (
            categoria == "correcao" and ano < PRIMEIRO_ANO_DA_CORRECAO
        ):
            continue
        valor = _numero(linha[i_valor]) / 1e6
        soma[ano][0] += valor
        if _de_titulos(linha[i_fonte]):
            soma[ano][1] += valor
    return {a: (v[0], v[1]) for a, v in sorted(soma.items()) if a >= PRIMEIRO_ANO_DA_CORRECAO}


def por_fonte() -> dict[int, tuple[float, float]]:
    dados = baixar_json(CKAN, params={"id": CONJUNTO_FONTE}, validade=6 * 3600, tempo_limite=180)
    csvs = [r for r in dados["result"]["resources"] if str(r.get("format", "")).lower() == "csv"]
    if not csvs:
        raise FonteForaDoArError(f"execução por fonte: nenhum CSV em {CONJUNTO_FONTE}")
    mais_novo = max(csvs, key=lambda r: str(r.get("last_modified") or r.get("created") or ""))
    return ler_por_fonte(baixar(str(mais_novo["url"]), validade=24 * 3600, tempo_limite=180))
