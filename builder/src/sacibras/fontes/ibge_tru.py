"""Tabelas de Recursos e Usos (TRU) do IBGE: quanto de imposto vai em cada produto.

Planilhas no FTP (`ftp.ibge.gov.br/Contas_Nacionais/Sistema_de_Contas_Nacionais/`), que responde
de fora do Brasil (testado em 09/12/2026). Lidas em 09/12/2026:

- Nível 68 (128 produtos), no zip `nivel_68_2010_2021_xls.zip` da edição de 2021: o mais novo
  com o produto aberto. `68_tab1_<ano>.xls`, aba `oferta`: oferta a preço de consumidor e os
  impostos sobre produtos (importação, IPI, ICMS, outros menos subsídios, total);
  `68_tab2_<ano>.xls`, aba `demanda`: exportação e consumo das famílias, por produto.
- Nível 12, só o ano de 2023 (`12_tab1_2023.xls`, `12_tab2_2023.xls`, na edição de 2023): os
  mesmos números em 12 grupos. Serve para levar a alíquota de 2021 a 2023: em 2022, a lei
  complementar 194 baixou o ICMS da energia, dos combustíveis e das telecomunicações, e o nível
  68 de 2022 e 2023 ainda não saiu.

A alíquota de um produto é o imposto sobre ele dividido pela oferta a preço de consumidor menos
a exportação (o que se exporta não paga ICMS, IPI nem PIS/Cofins). É uma média de todos os
usos do produto no país, não só o das famílias.

Metade do imposto sobre produtos (R$ 653 bi de R$ 1,30 tri em 2021) a TRU lança no consumo
intermediário: é o que as empresas pagam nos insumos e não recuperam como crédito (PIS/Cofins
cumulativo, ICMS de quem não toma crédito). Ele chega ao preço final embutido. `com_insumos`
leva esse imposto até o produto final pelo modelo de preços de Leontief, com a matriz de
produção (`producao`, produto × atividade), a de consumo intermediário (`CI`) e a importação da
própria TRU: a parte de imposto embutida no preço de cada atividade é a do imposto pago nos
insumos mais a embutida nos insumos, que vem das atividades que os produzem, na proporção da
produção nacional (o importado não traz imposto daqui, fora o de importação).
"""

from __future__ import annotations

import io
import zipfile
from dataclasses import dataclass

import xlrd  # type: ignore[import-untyped]

from sacibras.rede import FonteForaDoArError, baixar

SCN = "https://ftp.ibge.gov.br/Contas_Nacionais/Sistema_de_Contas_Nacionais"
NIVEL_68 = f"{SCN}/2021/tabelas_xls/tabelas_de_recursos_e_usos/nivel_68_2010_2021_xls.zip"
NIVEL_12 = f"{SCN}/{{ano}}/tabelas_xls/tabelas_de_recursos_e_usos/12_tab{{tab}}_{{ano}}.xls"
FONTE = "IBGE, Tabelas de Recursos e Usos"
ULTIMO_68 = 2021
ULTIMO_12 = 2023


@dataclass(frozen=True)
class Produto:
    codigo: str
    nome: str
    oferta: float
    """A preço de consumidor, R$ mi."""
    impostos: float
    """Impostos sobre o produto líquidos de subsídios, R$ mi."""
    exportacao: float
    familias: float
    """Consumo das famílias, R$ mi."""

    @property
    def aliquota(self) -> float:
        """Imposto em % do que fica no país (oferta menos exportação)."""
        base = self.oferta - self.exportacao
        return self.impostos / base * 100 if base > 0 else 0.0


def ler(tab1: bytes, tab2: bytes) -> dict[str, Produto]:
    """{código: Produto} das abas `oferta` e `demanda`. As colunas se acham pelo nome."""
    oferta = _linhas(tab1, "oferta")
    demanda = _linhas(tab2, "demanda")
    col_o = _colunas(tab1, "oferta")
    col_d = _colunas(tab2, "demanda")
    saida: dict[str, Produto] = {}
    for codigo, linha in oferta.items():
        outra = demanda.get(codigo)
        if outra is None:
            continue
        saida[codigo] = Produto(
            codigo,
            str(linha[1]).strip(),
            _num(linha[col_o["oferta"]]),
            _num(linha[col_o["impostos"]]),
            _num(outra[col_d["exportacao"]]),
            _num(outra[col_d["familias"]]),
        )
    if not saida:
        raise FonteForaDoArError("TRU: nenhum produto lido")
    return saida


def _folha(conteudo: bytes, nome: str) -> xlrd.sheet.Sheet:
    livro = xlrd.open_workbook(file_contents=conteudo)
    for folha in livro.sheets():
        if folha.name.strip().lower() == nome:
            return folha
    raise FonteForaDoArError(f"TRU: sem a aba {nome}")


def _linhas(conteudo: bytes, aba: str) -> dict[str, list[object]]:
    folha = _folha(conteudo, aba)
    saida: dict[str, list[object]] = {}
    for i in range(folha.nrows):
        linha = folha.row_values(i)
        codigo = str(linha[0]).strip()
        if isinstance(linha[0], float):
            codigo = f"{int(linha[0]):02d}"
        if codigo.isdigit():
            saida[codigo] = linha
    return saida


def _colunas(conteudo: bytes, aba: str) -> dict[str, int]:
    """A coluna de cada número, pelo texto do cabeçalho (as linhas antes da primeira de dados)."""
    folha = _folha(conteudo, aba)
    textos: dict[int, str] = {}
    for i in range(min(folha.nrows, 8)):
        for j, valor in enumerate(folha.row_values(i)):
            texto = " ".join(str(valor).lower().split())
            if texto:
                textos[j] = textos.get(j, "") + " " + texto
    procurar = {
        "oferta": ("oferta total a preço de consumidor",),
        "impostos": ("total de impostos líquidos de subsídios",),
        "exportacao": ("exportação",),
        "familias": ("consumo das famílias",),
    }
    saida: dict[str, int] = {}
    for nome, chaves in procurar.items():
        for j, texto in sorted(textos.items()):
            if any(c in texto for c in chaves):
                saida[nome] = j
                break
    if aba == "oferta":
        faltam = {"oferta", "impostos"} - set(saida)
    else:
        faltam = {"exportacao", "familias"} - set(saida)
    if faltam:
        raise FonteForaDoArError(f"TRU, aba {aba}: colunas que sumiram: {faltam}")
    return saida


def _num(valor: object) -> float:
    if isinstance(valor, float | int):
        return float(valor)
    texto = str(valor).strip().replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        return 0.0


Matriz = dict[str, dict[str, float]]
"""{produto: {atividade: R$ mi}}."""


@dataclass(frozen=True)
class Matrizes:
    producao: Matriz
    consumo_intermediario: Matriz
    importacao: dict[str, float]


def ler_matriz(conteudo: bytes, aba: str) -> Matriz:
    """Produto × atividade. A atividade é o código de 4 dígitos no começo do cabeçalho."""
    folha = _folha(conteudo, aba)
    atividades: dict[int, str] = {}
    for i in range(min(folha.nrows, 8)):
        for j, valor in enumerate(folha.row_values(i)):
            texto = str(valor).strip()
            # Só o cabeçalho: código e nome da atividade ("0191\nAgricultura, ...").
            if (
                j >= 2
                and isinstance(valor, str)
                and texto[:4].isdigit()
                and any(c.isalpha() for c in texto[4:])
            ):
                atividades[j] = texto[:4]
    if len(atividades) < 60:
        raise FonteForaDoArError(f"TRU, aba {aba}: só {len(atividades)} atividades")
    saida: Matriz = {}
    for codigo, linha in _linhas(conteudo, aba).items():
        if len(codigo) == 5:
            saida[codigo] = {a: _num(linha[j]) for j, a in atividades.items()}
    return saida


def ler_importacao(conteudo: bytes) -> dict[str, float]:
    return {
        c: _num(linha[2]) for c, linha in _linhas(conteudo, "importacao").items() if len(c) == 5
    }


def com_insumos(
    produtos: dict[str, Produto], aliquotas: dict[str, float], m: Matrizes
) -> dict[str, float]:
    """{produto: % de imposto no preço final, o do produto mais o embutido dos insumos}.

    x[a] (parte de imposto embutida no valor da produção da atividade a) resolve
    x = imposto dos insumos / produção + Σ insumo sem imposto × y[insumo] / produção, com
    y[p] = (parte nacional de p) × Σ (parte de a na produção de p) × x[a]. Iterado até parar.
    """
    producao_da_atividade: dict[str, float] = {}
    for linha in m.producao.values():
        for a, v in linha.items():
            producao_da_atividade[a] = producao_da_atividade.get(a, 0.0) + v
    parte: dict[str, dict[str, float]] = {}
    nacional: dict[str, float] = {}
    for p, linha in m.producao.items():
        total = sum(linha.values())
        parte[p] = {a: v / total for a, v in linha.items() if v} if total else {}
        importado = m.importacao.get(p, 0.0)
        nacional[p] = total / (total + importado) if total + importado else 0.0
    imposto_dos_insumos: dict[str, float] = {}
    for p, linha in m.consumo_intermediario.items():
        r = aliquotas.get(p, 0.0) / 100
        for a, v in linha.items():
            imposto_dos_insumos[a] = imposto_dos_insumos.get(a, 0.0) + r * v
    x = dict.fromkeys(producao_da_atividade, 0.0)
    y = dict.fromkeys(m.producao, 0.0)
    for _ in range(200):
        y = {p: nacional[p] * sum(s * x[a] for a, s in parte[p].items()) for p in m.producao}
        novo: dict[str, float] = {}
        for a, g in producao_da_atividade.items():
            if g <= 0:
                novo[a] = 0.0
                continue
            embutido = sum(
                linha.get(a, 0.0) * (1 - aliquotas.get(p, 0.0) / 100) * y[p]
                for p, linha in m.consumo_intermediario.items()
            )
            novo[a] = (imposto_dos_insumos.get(a, 0.0) + embutido) / g
        if max(abs(novo[a] - x[a]) for a in x) < 1e-9:
            x = novo
            break
        x = novo
    return {
        p: aliquotas.get(p, 0.0) + (100 - aliquotas.get(p, 0.0)) * y.get(p, 0.0) for p in produtos
    }


def matrizes_68(ano: int) -> Matrizes:
    corpo = baixar(NIVEL_68, validade=30 * 24 * 3600, tempo_limite=300)
    with zipfile.ZipFile(io.BytesIO(corpo)) as z:
        nomes = {n.rsplit("/", 1)[-1]: n for n in z.namelist()}
        tab1 = z.read(nomes[f"68_tab1_{ano}.xls"])
        tab2 = z.read(nomes[f"68_tab2_{ano}.xls"])
    return Matrizes(ler_matriz(tab1, "producao"), ler_matriz(tab2, "ci"), ler_importacao(tab1))


def nivel_68(ano: int) -> dict[str, Produto]:
    """Os 128 produtos de um ano de 2010 a 2021."""
    corpo = baixar(NIVEL_68, validade=30 * 24 * 3600, tempo_limite=300)
    with zipfile.ZipFile(io.BytesIO(corpo)) as z:
        nomes = {n.rsplit("/", 1)[-1]: n for n in z.namelist()}
        try:
            tab1 = z.read(nomes[f"68_tab1_{ano}.xls"])
            tab2 = z.read(nomes[f"68_tab2_{ano}.xls"])
        except KeyError as erro:
            raise FonteForaDoArError(f"TRU nível 68: sem o ano {ano}") from erro
    return ler(tab1, tab2)


def nivel_12(ano: int = ULTIMO_12) -> dict[str, Produto]:
    """Os 12 grupos do ano (a edição do próprio ano)."""
    tab1 = baixar(NIVEL_12.format(ano=ano, tab=1), validade=30 * 24 * 3600)
    tab2 = baixar(NIVEL_12.format(ano=ano, tab=2), validade=30 * 24 * 3600)
    return ler(tab1, tab2)


def grupo_de_12(codigo: str) -> str:
    """O grupo do nível 12 de um produto do nível 68, pela divisão da CNAE (os 2 primeiros
    dígitos). Educação e saúde públicas vão para a administração pública."""
    if codigo in ("85911", "86911"):
        return "12"
    divisao = int(codigo[:2])
    faixas = [
        (2, "01"),
        (9, "02"),
        (33, "03"),
        (39, "04"),
        (43, "05"),
        (47, "06"),
        (53, "07"),
        (56, "11"),
        (63, "08"),
        (66, "09"),
        (68, "10"),
        (82, "11"),
        (84, "12"),
    ]
    for ate, grupo in faixas:
        if divisao <= ate:
            return grupo
    return "11"


def aliquotas(produtos: dict[str, Produto]) -> dict[str, float]:
    return {c: p.aliquota for c, p in produtos.items()}


def levar_a(
    base: dict[str, Produto], novo_12: dict[str, Produto]
) -> tuple[dict[str, float], dict[str, float]]:
    """As alíquotas do nível 68 levadas ao ano do nível 12: cada produto multiplicado pela
    razão entre a alíquota do grupo dele no ano novo e no ano da base (esta, somada do 68).
    Devolve (alíquotas, fator de cada grupo)."""
    somas: dict[str, list[float]] = {}
    for codigo, p in base.items():
        s = somas.setdefault(grupo_de_12(codigo), [0.0, 0.0])
        s[0] += p.impostos
        s[1] += p.oferta - p.exportacao
    fatores: dict[str, float] = {}
    for grupo, (imp, b) in somas.items():
        antigo = imp / b * 100 if b > 0 else 0.0
        novo = novo_12[grupo].aliquota if grupo in novo_12 else antigo
        fatores[grupo] = novo / antigo if antigo > 0 else 1.0
    return (
        {c: p.aliquota * fatores[grupo_de_12(c)] for c, p in base.items()},
        fatores,
    )
