"""Microdados da Pesquisa de Orçamentos Familiares (POF) do IBGE, lidos família a família.

Fica no FTP (`ftp.ibge.gov.br/Orcamentos_Familiares/`), que responde de fora do Brasil
(testado em 09/12/2026). Os microdados da POF 2024-2025 saíram em 27/11/2026; os da
2017-2018, em 2019 (refeitos em 13/07/2023). São arquivos de texto de largura fixa, um por
registro, e o dicionário (`Dicionários de váriaveis.xls`, no zip da documentação) dá a posição
de cada variável. O `sacibras pof` lê a posição no dicionário, nunca de memória.

A receita para pôr cada valor em reais por mês é a das memórias de cálculo do IBGE (o programa
em R da "Tabela de Despesa Geral", no zip `Memoria_de_Calculo` da POF 2024-2025; lido em
09/12/2026): valor deflacionado × fator de anualização, vezes o número de meses nos quadros que
informam valor mensal, dividido por 12. O código do item tem 8 dígitos (7 na POF 2017-2018); os
2 últimos são sinônimos, e o tradutor do IBGE usa os outros (`CODIGO = V9001 // 100`).

O que sai daqui é a família (a "unidade de consumo") com o peso, os moradores, a renda bruta,
o gasto de consumo em cada grupo do tradutor do IBGE e o imposto que ela mesma declara pagar.
A conta do imposto por décimo fica em `modelos/incidencia.py`.

Este módulo não roda no build: os arquivos somam ~150 MB compactados e só mudam a cada POF.
O `sacibras pof` roda à mão e grava o resultado em `dados/incidencia.json`.
"""

from __future__ import annotations

import io
import zipfile
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

import httpx
import xlrd  # type: ignore[import-untyped]

from sacibras.rede import FonteForaDoArError, cliente

FTP = "https://ftp.ibge.gov.br/Orcamentos_Familiares"
FONTE = "IBGE, Pesquisa de Orçamentos Familiares (microdados)"


@dataclass(frozen=True)
class Edicao:
    ano: int
    """O ano de início da pesquisa (2024 para a POF 2024-2025)."""
    nome: str
    pasta: str
    dados: str
    documentacao: str
    tradutores: str
    replicas: bool
    """Se a edição traz os pesos de replicação (só a 2024-2025)."""
    mensais: dict[str, set[int] | None]
    """Quadros com valor mensal, que se multiplica pelo número de meses (`None`: todos). Da
    memória de cálculo de cada POF, lida em 09/12/2026; os números dos quadros mudaram."""


EDICOES = {
    2024: Edicao(
        2024,
        "POF 2024-2025",
        f"{FTP}/Pesquisa_de_Orcamentos_Familiares_2024_2025/Microdados",
        "Dados_20261127.zip",
        "Documentacao_20261127.zip",
        "Tradutores_das_Tabelas.zip",
        replicas=True,
        mensais={
            "aluguel": None,
            "coletiva": {7, 9},
            "caderneta": set(),
            "individual": {23, 25, 28, 29, 30, 31, 33},
            "trabalho": None,
            "outros": {3, 5, 6, 7},
        },
    ),
    2017: Edicao(
        2017,
        "POF 2017-2018",
        f"{FTP}/Pesquisa_de_Orcamentos_Familiares_2017_2018/Microdados",
        "Dados_20230713.zip",
        "Documentacao_20230713.zip",
        "Tradutores_20230713.zip",
        replicas=False,
        mensais={
            "aluguel": None,
            "coletiva": {10, 19},
            "caderneta": set(),
            "individual": {44, 47, 48, 49, 50},
            "trabalho": None,
            "outros": {54},
        },
    ),
}

# Registros (arquivo de dados, aba do dicionário). Os nomes das abas mudam de uma POF para a
# outra só na caixa e nos acentos; acham-se pelo começo.
ARQUIVOS = {
    "morador": ("MORADOR.txt", "Morador"),
    "aluguel": ("ALUGUEL_ESTIMADO.txt", "Aluguel Estimado"),
    "coletiva": ("DESPESA_COLETIVA.txt", "Despesa Coletiva"),
    "caderneta": ("CADERNETA_COLETIVA.txt", "Caderneta Coletiva"),
    "individual": ("DESPESA_INDIVIDUAL.txt", "Despesa Individual"),
    "trabalho": ("RENDIMENTO_TRABALHO.txt", "Rendimento do Trabalho"),
    "outros": ("OUTROS_RENDIMENTOS.txt", "Outros Rendimentos"),
    "replicas": ("PESOS_REPLICACAO.txt", "Pesos de Replicação"),
}

# Itens que são imposto pago direto, pelo código do tradutor (`V9001 // 100`): o da POF
# 2024-2025 e o da 2017-2018, lidos no cadastro de produtos de cada uma em 09/12/2026. Taxas do
# Detran, emplacamento, conselho de classe e contribuição sindical ficam fora (não são imposto
# na classificação da OCDE, ou deixaram de ser obrigatórias).
IPTU_ITR = {"207007", "207008", "428007", "428008", "10006", "10007", "47006", "47007"}
IPVA = {"431001", "431018", "50001", "50017"}
IOF = {"433004", "48004"}
IR_COMPLEMENTO = {"433010", "48031"}
INSS_CONTA_PROPRIA = {"433005", "48005"}
MEI = {"433035", "48037"}
"""O DAS do MEI: quase todo é o INSS do próprio microempreendedor (5 % do mínimo)."""

# O que a família recebe do governo, pelo código do item no registro Outros Rendimentos: o da POF
# 2024-2025 (6 dígitos, `Tradutor_Rendimento_Monetário.xlsx`) e o da 2017-2018 (5 dígitos,
# `Tradutor_Rendimento.xls` com os nomes do `Cadastro de Produtos.xls`), lidos em 09/12/2026.
# Fica fora o que não vem do governo brasileiro: previdência privada, aposentadoria de outro
# país, pensão alimentícia, bolsa de estudo (não diz quem paga), cesta básica em dinheiro (vem do
# patrão), indenização de seguro.
APOSENTADORIA = {
    # INSS e regimes próprios, aposentadoria e pensão, com o 13º (grupos 121 e 122 do IBGE).
    *("506001", "506002", "506003", "506004", "508001", "508002", "508003", "508004"),
    *("54004", "54005", "54006", "54007", "55003", "55004", "55005", "55006"),
}
ASSISTENCIA = {
    # Bolsa Família e o abono natalino dele, BPC, auxílio-gás, outros programas de transferência,
    # material escolar, Auxílio Reconstrução, Volta por Cima (RS), Pé-de-Meia (e o saque),
    # auxílio-estiagem, Garantia-Safra, Bolsa Floresta, Auxílio Mãe Guardiã, outros benefícios
    # sociais mensais, MEI RS Calamidades, auxílio-natalidade da LOAS.
    *("505001", "508008", "505002", "505003", "505004", "505005", "505006", "505007"),
    *("505008", "509051", "506007", "506013", "506014", "506015", "506018", "506019", "509037"),
    # 2017-2018: Bolsa Família/PETI, abono natalino, BPC, outros programas, auxílio a portador de
    # deficiência, auxílio-estiagem, auxílio-morte da LOAS, ajuda de custo do SUS.
    *("54001", "55066", "54002", "54003", "54024", "54027", "55056", "55065"),
}
AUXILIOS = {
    # Seguro-desemprego, seguro-defeso, abono do PIS/Pasep, salário-família, auxílio-doença,
    # salário-maternidade, acidente de trabalho, auxílio-reclusão, 13º desses benefícios.
    *("506006", "506008", "504015", "503005", "506009", "506010", "506011", "506012", "508010"),
    *("55017", "55018", "55009", "54009", "55036", "55045", "54030", "55062"),
}
RESTITUICAO_IR = {"509003", "55019"}
"""A restituição do IR entra como rendimento na POF; aqui, abate o IR da família."""

Chave = tuple[str, str, str]
"""(COD_UPA, NUM_DOM, NUM_UC): a unidade de consumo."""

Layout = dict[str, tuple[int, int, int]]
"""{variável: (início, tamanho, casas decimais)}, início contado de 1 como no dicionário."""


@dataclass
class Familia:
    peso: float = 0.0
    moradores: int = 0
    renda: float = 0.0
    """Renda bruta total por mês (`RENDA_TOTAL`: monetária e não monetária), em R$ de jan/2025
    (POF 2024-2025) ou jan/2018 (POF 2017-2018), como o IBGE deflaciona."""
    consumo: dict[str, float] = field(default_factory=dict)
    """{grupo do tradutor: R$ por mês}. O grupo é o nível mais fino que o tradutor dá (ver
    `grupo_do_item`)."""
    ir: float = 0.0
    """IR descontado no trabalho e nas aposentadorias, mais o complemento da declaração."""
    previdencia: float = 0.0
    """INSS ou regime próprio descontado do salário, mais o pago por conta própria e o MEI."""
    iss: float = 0.0
    """ISS e outros impostos descontados do que o trabalhador recebe (autônomo, sobretudo)."""
    outros_descontos: float = 0.0
    """Desconto sobre 13º, férias, aposentadoria e pensão: IR e previdência juntos."""
    patrimonio: float = 0.0
    """IPTU, ITR e IPVA."""
    iof: float = 0.0
    aposentadoria: float = 0.0
    """Aposentadoria e pensão do INSS e dos regimes próprios (com o 13º), R$ por mês."""
    assistencia: float = 0.0
    """Bolsa Família, BPC, auxílio-gás, Pé-de-Meia e outros programas de governo, R$ por mês."""
    auxilios: float = 0.0
    """Seguro-desemprego, defeso, abono do PIS/Pasep, auxílio-doença, salário-maternidade e os
    outros benefícios curtos da previdência pública, R$ por mês."""
    salario_privado_com_inss: float = 0.0
    """Salário bruto de empregado do setor privado com desconto de previdência: a base em que o
    patrão paga a contribuição dele (a POF 2024-2025 não pergunta pela carteira assinada; quem
    tem desconto de INSS está no emprego formal)."""
    replicas: list[float] = field(default_factory=list)


# ---------------------------------------------------------------------- arquivos


def baixar_zip(url: str, destino: Path) -> Path:
    """Baixa para o disco (em pedaços: o zip de dados passa de 140 MB) se ainda não está lá."""
    if destino.exists() and destino.stat().st_size > 0:
        return destino
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_suffix(".parcial")
    try:
        with cliente().stream("GET", url, timeout=600) as resposta:
            resposta.raise_for_status()
            with parcial.open("wb") as saida:
                for pedaco in resposta.iter_bytes(1 << 20):
                    saida.write(pedaco)
    except httpx.HTTPError as erro:
        raise FonteForaDoArError(f"POF: {url} não baixou ({erro})") from erro
    parcial.rename(destino)
    return destino


def preparar(edicao: Edicao, pasta: Path) -> Path:
    """Baixa e abre os três zips da edição em `pasta/<ano>/`. Devolve a pasta aberta."""
    alvo = pasta / str(edicao.ano)
    for nome in (edicao.dados, edicao.documentacao, edicao.tradutores):
        arquivo = baixar_zip(f"{edicao.pasta}/{nome}", alvo / "zip" / nome)
        marca = alvo / f".{nome}.aberto"
        if not marca.exists():
            with zipfile.ZipFile(arquivo) as z:
                for info in z.infolist():
                    if info.is_dir():
                        continue
                    nome_certo = Path(_nome_do_zip(info)).name
                    if _precisa(nome_certo):
                        (alvo / nome_certo).write_bytes(z.read(info))
            marca.touch()
    return alvo


def _precisa(nome: str) -> bool:
    """Só o que a conta lê (o consumo alimentar da POF 2017-2018 sozinho tem 640 MB)."""
    return nome in {a for a, _ in ARQUIVOS.values()} or nome.startswith(
        ("Dicion", "Tradutor_Despesa_Geral", "Tradutor_Alimenta")
    )


def _nome_do_zip(info: zipfile.ZipInfo) -> str:
    """O zip do IBGE grava o nome em cp437 sem a marca de UTF-8; os acentos vêm do cp850."""
    if info.flag_bits & 0x800:
        return info.filename
    try:
        return info.filename.encode("cp437").decode("cp850")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return info.filename


def _achar(pasta: Path, comeco: str) -> Path:
    for arquivo in sorted(pasta.iterdir()):
        if arquivo.name.lower().startswith(comeco.lower()):
            return arquivo
    raise FonteForaDoArError(f"POF: sem o arquivo {comeco}* em {pasta}")


# ---------------------------------------------------------------------- dicionário


def layouts(dicionario: bytes) -> dict[str, Layout]:
    """{aba do dicionário: layout}. Linha de variável: posição, tamanho, decimais, código."""
    livro = xlrd.open_workbook(file_contents=dicionario)
    saida: dict[str, Layout] = {}
    for folha in livro.sheets():
        layout: Layout = {}
        for i in range(folha.nrows):
            linha = folha.row_values(i)
            if len(linha) < 4:
                continue
            inicio, tamanho, casas, codigo = linha[:4]
            if not isinstance(inicio, float) or not isinstance(tamanho, float):
                continue
            codigo = str(codigo).strip().upper()
            if codigo:
                layout[codigo] = (int(inicio), int(tamanho), int(casas or 0))
        saida[folha.name.strip()] = layout
    return saida


def _aba(todos: dict[str, Layout], nome: str) -> Layout:
    for aba, layout in todos.items():
        if _sem_acento(aba).lower() == _sem_acento(nome).lower():
            return layout
    raise FonteForaDoArError(f"POF: o dicionário não tem a aba {nome}")


def _sem_acento(texto: str) -> str:
    import unicodedata

    return "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))


def _campo(linha: str, layout: Layout, nome: str) -> str:
    inicio, tamanho, _ = layout[nome]
    return linha[inicio - 1 : inicio - 1 + tamanho].strip()


def _numero(linha: str, layout: Layout, nome: str) -> float:
    """Valor numérico; branco é zero. O arquivo traz o ponto decimal escrito."""
    texto = _campo(linha, layout, nome)
    if not texto:
        return 0.0
    try:
        return float(texto)
    except ValueError:
        return 0.0


def _linhas(arquivo: Path) -> Iterator[str]:
    with arquivo.open(encoding="latin-1") as entrada:
        yield from entrada


# ---------------------------------------------------------------------- tradutor


@dataclass(frozen=True)
class Item:
    variavel: str
    """Qual valor do registro conta: `V8000` (o gasto) ou uma dedução."""
    grupo: str
    """O nível mais fino que o tradutor dá; o da alimentação vem do tradutor dela."""
    consumo: bool
    """Se o IBGE conta o item em "Despesas de Consumo" (nível 2 = 11) ou em serviços bancários."""


def tradutor(geral: bytes, alimentacao: bytes) -> dict[tuple[str, str], Item]:
    """{(código, variável): Item}. Código como o tradutor do IBGE (6 dígitos em 2024-2025)."""
    saida: dict[tuple[str, str], Item] = {}
    comida: dict[str, str] = {}
    for linha in _tabela_xls(alimentacao):
        codigo = _codigo(linha.get("CODIGO", ""))
        if codigo and linha.get("NIVEL_2"):
            comida[codigo] = "A" + linha["NIVEL_2"]
    for linha in _tabela_xls(geral):
        codigo = _codigo(linha.get("CODIGO", ""))
        if not codigo:
            continue
        variavel = linha.get("VARIAVEL", "v8000").lower().removesuffix("_defla")
        variavel = {"v1904": "v020904", "v531112": "v05021212", "v531122": "v05021222"}.get(
            variavel, variavel
        )
        variavel = {"v531132": "v05021232"}.get(variavel, variavel)
        nivel_2 = linha.get("NIVEL_2", "")
        nivel_3 = linha.get("NIVEL_3", "")
        mais_fino = linha.get("NIVEL_5") or linha.get("NIVEL_4") or nivel_3 or nivel_2
        if nivel_3 == "1101":
            mais_fino = comida.get(codigo, "A116")
        saida[(codigo, variavel)] = Item(variavel, mais_fino, nivel_2 == "11" or nivel_3 == "1203")
    return saida


def _codigo(texto: str) -> str:
    """Sem zeros à esquerda, como `V9001 // 100` sai do arquivo de dados."""
    return str(int(texto)) if texto.isdigit() else ""


def _tabela_xls(conteudo: bytes) -> list[dict[str, str]]:
    """A primeira folha como lista de dicionários, com o cabeçalho em maiúsculas."""
    livro = xlrd.open_workbook(file_contents=conteudo)
    folha = livro.sheet_by_index(0)
    cabecalho = [str(c).strip().upper() for c in folha.row_values(0)]
    linhas: list[dict[str, str]] = []
    for i in range(1, folha.nrows):
        valores = folha.row_values(i)
        linha: dict[str, str] = {}
        for nome, valor in zip(cabecalho, valores, strict=False):
            if isinstance(valor, float):
                valor = str(int(valor)) if valor == int(valor) else str(valor)
            linha[nome] = str(valor).strip()
        linhas.append(linha)
    return linhas


# ---------------------------------------------------------------------- leitura


def ler(edicao: Edicao, pasta: Path) -> dict[Chave, Familia]:
    """As famílias da edição, com o que a conta precisa. `pasta` é a de `preparar`."""
    todos = layouts(_achar(pasta, "Dicion").read_bytes())
    trad = tradutor(
        _achar(pasta, "Tradutor_Despesa_Geral").read_bytes(),
        _achar(pasta, "Tradutor_Alimenta").read_bytes(),
    )
    familias: dict[Chave, Familia] = {}

    layout = _aba(todos, ARQUIVOS["morador"][1])
    for linha in _linhas(pasta / ARQUIVOS["morador"][0]):
        chave = _chave(linha, layout)
        familia = familias.setdefault(chave, Familia())
        familia.peso = _numero(linha, layout, "PESO_FINAL")
        familia.renda = _numero(linha, layout, "RENDA_TOTAL")
        familia.moradores += 1

    for registro in ("aluguel", "coletiva", "caderneta", "individual", "trabalho", "outros"):
        arquivo, aba = ARQUIVOS[registro]
        layout = _aba(todos, aba)
        for linha in _linhas(pasta / arquivo):
            achada = familias.get(_chave(linha, layout))
            if achada is None:
                continue
            _somar(registro, linha, layout, achada, trad, edicao.mensais[registro])

    if edicao.replicas:
        arquivo, aba = ARQUIVOS["replicas"]
        layout = _aba(todos, aba)
        nomes = sorted((n for n in layout if n.startswith("REP_POF_")), key=lambda n: int(n[8:]))
        por_domicilio: dict[tuple[str, str], list[float]] = {}
        for linha in _linhas(pasta / arquivo):
            chave_dom = (_campo(linha, layout, "COD_UPA"), _campo(linha, layout, "NUM_DOM"))
            por_domicilio[chave_dom] = [_numero(linha, layout, n) for n in nomes]
        for (upa, dom, _), familia in familias.items():
            familia.replicas = por_domicilio.get((upa, dom), [])
    return familias


def _chave(linha: str, layout: Layout) -> Chave:
    return (
        _campo(linha, layout, "COD_UPA"),
        _campo(linha, layout, "NUM_DOM"),
        _campo(linha, layout, "NUM_UC"),
    )


def _mensal(quadros: set[int] | None, linha: str, layout: Layout, variavel: str) -> float:
    """R$ por mês, pela receita do IBGE."""
    valor = _numero(linha, layout, variavel)
    if not valor:
        return 0.0
    fator = _numero(linha, layout, "FATOR_ANUALIZACAO")
    quadro = int(_numero(linha, layout, "QUADRO")) if "QUADRO" in layout else 0
    # A dedução do INSS da despesa coletiva é sempre mensal (memória de cálculo).
    if quadros is None or quadro in quadros or variavel in ("V020904_DEFLA", "V1904_DEFLA"):
        valor *= _numero(linha, layout, "V9011") or 1.0
    return valor * fator / 12


def _somar(
    registro: str,
    linha: str,
    layout: Layout,
    familia: Familia,
    trad: dict[tuple[str, str], Item],
    quadros: set[int] | None,
) -> None:
    codigo = str(int(_numero(linha, layout, "V9001")) // 100)
    if registro == "trabalho":
        posicao = _posicao(linha, layout)
        bruto = _mensal(quadros, linha, layout, "V8500_DEFLA")
        inss = _mensal(quadros, linha, layout, _var(layout, "V05021212", "V531112"))
        familia.previdencia += inss
        familia.ir += _mensal(quadros, linha, layout, _var(layout, "V05021222", "V531122"))
        familia.iss += _mensal(quadros, linha, layout, _var(layout, "V05021232", "V531132"))
        if posicao == "3" and inss > 0:
            familia.salario_privado_com_inss += bruto
        return
    if registro == "outros":
        # O desconto sobre 13º, férias, aposentadoria e pensão vem num campo só (`V8501`), sem
        # separar o IR da previdência; o IBGE o põe em "Outras despesas correntes". Aqui conta
        # como imposto sobre a renda e previdência, junto, e o gráfico junta os dois blocos.
        familia.outros_descontos += _mensal(quadros, linha, layout, "V8501_DEFLA")
        if codigo in APOSENTADORIA:
            familia.aposentadoria += _mensal(quadros, linha, layout, "V8500_DEFLA")
        elif codigo in ASSISTENCIA:
            familia.assistencia += _mensal(quadros, linha, layout, "V8500_DEFLA")
        elif codigo in AUXILIOS:
            familia.auxilios += _mensal(quadros, linha, layout, "V8500_DEFLA")
        elif codigo in RESTITUICAO_IR:
            familia.ir -= _mensal(quadros, linha, layout, "V8500_DEFLA")
        return
    if registro == "coletiva":
        inss = _mensal(quadros, linha, layout, _var(layout, "V020904_DEFLA", "V1904_DEFLA"))
        if inss:
            # O INSS que a família recolhe para a empregada doméstica é contribuição do patrão
            # pago pela família: entra como previdência dela.
            familia.previdencia += inss
    valor = _mensal(quadros, linha, layout, "V8000_DEFLA")
    if not valor:
        return
    if codigo in IPTU_ITR or codigo in IPVA:
        familia.patrimonio += valor
    elif codigo in IOF:
        familia.iof += valor
    elif codigo in IR_COMPLEMENTO:
        familia.ir += valor
    elif codigo in INSS_CONTA_PROPRIA or codigo in MEI:
        familia.previdencia += valor
    else:
        item = trad.get((codigo, "v8000"))
        if item is not None and item.consumo:
            familia.consumo[item.grupo] = familia.consumo.get(item.grupo, 0.0) + valor


def _var(layout: Layout, nova: str, antiga: str) -> str:
    """O nome da variável muda entre as POFs (V05021212 em 2024-2025, V531112 em 2017-2018)."""
    for nome in (f"{nova}_DEFLA", f"{antiga}_DEFLA", nova, antiga):
        if nome in layout:
            return nome
    raise FonteForaDoArError(f"POF: sem a variável {nova} nem {antiga}")


def _posicao(linha: str, layout: Layout) -> str:
    """Posição na ocupação: 3 é empregado do setor privado nas duas POFs."""
    for nome in ("V050203", "V5302"):
        if nome in layout:
            return _campo(linha, layout, nome)
    return ""


def resumo_de_leitura(familias: dict[Chave, Familia]) -> dict[str, float]:
    """Totais por mês, em R$ bi, para conferir contra as tabelas publicadas pelo IBGE."""
    peso = sum(f.peso for f in familias.values())
    renda = sum(f.peso * f.renda for f in familias.values())
    consumo = sum(f.peso * sum(f.consumo.values()) for f in familias.values())
    return {
        "familias_mi": peso / 1e6,
        "pessoas_mi": sum(f.peso * f.moradores for f in familias.values()) / 1e6,
        "renda_media": renda / peso,
        "consumo_medio": consumo / peso,
    }


def ler_bytes(arquivo: Path) -> io.BytesIO:
    return io.BytesIO(arquivo.read_bytes())
