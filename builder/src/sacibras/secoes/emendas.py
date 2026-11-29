"""Emendas parlamentares (Caio, 29/11/2026: *"pra onde vai emendas parlamentares? [...] quais
parlamentares recebem mais emendas? Ou só info por Estado/cidade?"*). O desenho e as decisões
estão em docs/PROPOSTA-EMENDAS.md.

Duas contas, ditas na tela: o **pago** por mês (o caixa, com restos de anos anteriores) para
quanto, quem e onde; o **empenhado** por ano da emenda para a área. Quem indica sai por
partido, só das emendas individuais (Caio, 29/11/2026: *"ligar o valor por partido ao invés
do parlamentar"*, no lugar do ranking por nome da decisão B).
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import date

from sacibras import contas, leis
from sacibras.fontes import cgu_emendas, parlamentares
from sacibras.fontes.cgu_emendas import BANCADA, COMISSAO, INDIVIDUAL, PIX, RELATOR, Emendas
from sacibras.schema import Grafico, LinhaTabela, Tabela
from sacibras.secoes.base import br, com_variantes, grafico, periodo, serie, variante
from sacibras.tipos import Ponto

NOMES = {
    INDIVIDUAL: "Individual, com finalidade",
    PIX: "Individual Pix",
    BANCADA: "Bancada estadual",
    COMISSAO: "Comissão",
    RELATOR: "Relator",
}
PRIMEIRO_ANO = 2016
"""Antes disso o arquivo por favorecido vem quase vazio."""
AREAS = 5
SEM = "Sem partido identificado"
OUTROS = "Outros partidos"
MENOR_PARTIDO = 20e6


def _por_ano(mensal: dict[date, float], ano: int) -> float:
    return sum(v for d, v in mensal.items() if d.year == ano)


def pecas(
    e: Emendas,
    ipca: list[Ponto],
    discricionarias: list[Ponto] | None,
    populacao: dict[str, float],
    fonte_ipca: str,
    fonte_rtn: str = "",
) -> tuple[list[Grafico], list[Tabela]]:
    """`discricionarias`: a despesa discricionária mensal do RTN, em R$ milhões. `populacao`:
    {UF: habitantes}. "Último ano" é o último inteiro (o do mês mais novo é parcial)."""
    ultimo, corrente = e.ultimo_mes.year - 1, e.ultimo_mes.year
    anos = list(range(PRIMEIRO_ANO, ultimo + 1))
    indice = contas.indice_de_precos(ipca)
    base = max(d for d in indice if d <= e.ultimo_mes)

    def reais(tipo: str, ano: int) -> float:
        mensal = [(d, v) for d, v in sorted(e.pago.get(tipo, {}).items()) if d.year == ano]
        return sum(v for _, v in contas.a_precos_de(mensal, indice, base)) / 1e9

    def nominal(ano: int) -> float:
        return sum(_por_ano(m, ano) for m in e.pago.values()) / 1e9

    por_tipo = grafico(
        "emendas-por-tipo",
        "Emendas parlamentares pagas, por tipo",
        [
            serie(t, nome, [(date(a, 1, 1), reais(t, a)) for a in anos], casas=1)
            for t, nome in NOMES.items()
        ],
        tipo="empilhado",
        total="Total",
        unidade=f"R$ bilhões de {periodo(base, 'M')}",
        casas=1,
        periodicidade="A",
        fonte=f"{cgu_emendas.FONTE}; IPCA: {fonte_ipca}",
        manchete=(
            f"Em {ultimo}, R$ {br(nominal(ultimo))} bi pagos; em {corrente}, até "
            f"{periodo(e.ultimo_mes, 'M')}, R$ {br(nominal(corrente))} bi."
        ),
        nota=(
            "Pelo mês do pagamento, com restos de anos anteriores. Individual Pix: "
            "transferência especial, sem finalidade definida."
        ),
    )
    if discricionarias:
        disc: dict[int, float] = {}
        for d, v in discricionarias:
            disc[d.year] = disc.get(d.year, 0.0) + v * 1e6
        parte = [(date(a, 1, 1), nominal(a) * 1e11 / disc[a]) for a in anos if disc.get(a)]
        por_tipo = com_variantes(
            por_tipo,
            "R$ de hoje",
            variante(
                "discricionaria",
                "Contra a discricionária",
                "Emendas pagas, em % da despesa discricionária",
                [serie("parte", "Emendas pagas", parte, casas=1)],
                unidade="% da discricionária",
                periodicidade="A",
                nota=(
                    "Cálculo próprio. É uma comparação de tamanho: nem toda emenda é despesa "
                    "discricionária."
                ),
                fonte=f"{cgu_emendas.FONTE}; {fonte_rtn}",
            ),
        )

    # Para quê: a parte de cada área no empenhado do ano da emenda.
    no_ultimo = e.por_funcao.get(ultimo, {})
    maiores = sorted(no_ultimo, key=lambda f: -no_ultimo[f])[:AREAS]
    outras = sorted({f for a in anos for f in e.por_funcao.get(a, {})} - set(maiores))

    def parte_de(ano: int, funcoes: list[str]) -> float:
        do_ano = e.por_funcao.get(ano, {})
        total = sum(do_ano.values())
        return sum(do_ano.get(f, 0.0) for f in funcoes) / total * 100 if total else 0.0

    areas = [
        serie(f"area-{i}", nome, [(date(a, 1, 1), parte_de(a, [nome])) for a in anos], casas=1)
        for i, nome in enumerate(maiores)
    ]
    areas.append(
        serie(
            "outras",
            "Outras áreas",
            [(date(a, 1, 1), parte_de(a, outras)) for a in anos],
            casas=1,
        )
    )
    por_funcao = grafico(
        "emendas-por-funcao",
        "Para quê: as emendas por área",
        areas,
        tipo="empilhado",
        unidade="% do empenhado",
        casas=1,
        periodicidade="A",
        fonte=f"{cgu_emendas.FONTE}; cálculo próprio",
        manchete=(
            f"Nas emendas de {ultimo}, {maiores[0]}: "
            f"{br(parte_de(ultimo, maiores[:1]))} % do empenhado."
            if maiores
            else ""
        ),
        nota="Pelo ano da emenda. A área não diz se a obra ou o serviço saiu.",
    )

    colunas = [*anos[-5:], corrente]
    linhas = [
        LinhaTabela(
            rotulo=nome,
            valores=[round(_por_ano(e.pago.get(t, {}), a) / 1e9, 1) for a in colunas],
            unidade="",
            casas=1,
        )
        for t, nome in NOMES.items()
    ]
    linhas.append(
        LinhaTabela(
            rotulo="Total",
            valores=[round(nominal(a), 1) for a in colunas],
            unidade="",
            casas=1,
        )
    )
    tipos = Tabela(
        id="emendas-tipos",
        titulo="Emendas pagas, por tipo",
        subtitulo=f"R$ bilhões da época, pelo ano do pagamento (até {periodo(e.ultimo_mes, 'M')})",
        colunas=[*(str(a) for a in colunas[:-1]), f"{corrente} (parcial)"],
        linhas=linhas,
        fonte=cgu_emendas.FONTE,
        nota="Bancada e comissão são coletivas. Relator: o que ainda se paga de anos passados.",
    )

    por_uf = e.publico_por_uf.get(ultimo, {})
    estados = sorted(
        ((u, v, v / populacao[u]) for u, v in por_uf.items() if populacao.get(u)),
        key=lambda x: -x[2],
    )
    tabela_uf = Tabela(
        id="emendas-por-estado",
        titulo="Para onde: emendas pagas em cada estado",
        subtitulo=f"{ultimo}, a prefeituras, governos estaduais e fundos deles",
        colunas=["R$ por habitante", "R$ milhões"],
        linhas=[
            LinhaTabela(rotulo=u, valores=[round(h), round(v / 1e6)], unidade="", casas=0)
            for u, v, h in estados
        ],
        fonte=f"{cgu_emendas.FONTE}; população: SICONFI (IBGE); cálculo próprio",
        nota="Fica fora o pago a empresas e entidades, que podem gastar em outro estado.",
    )

    return [por_tipo, por_funcao], [tipos, tabela_uf]


def por_partido(e: Emendas, partidos: dict[str, str], chave: Callable[[str], str]) -> Tabela:
    """As emendas individuais pagas no último ano inteiro, somadas por partido do autor."""
    ano = e.ultimo_mes.year - 1
    pago: dict[str, float] = {}
    quantos: dict[str, int] = {}
    for nome, valor in e.por_autor.get(ano, {}).items():
        partido = partidos.get(chave(nome), SEM)
        pago[partido] = pago.get(partido, 0.0) + valor
        quantos[partido] = quantos.get(partido, 0) + 1
    if not pago or pago.get(SEM, 0.0) > sum(pago.values()) * 0.1:
        raise ValueError(f"emendas: mais de 10 % do valor de {ano} sem partido")
    for k in [k for k, v in pago.items() if k != SEM and v < MENOR_PARTIDO]:
        pago[OUTROS] = pago.get(OUTROS, 0.0) + pago.pop(k)
        quantos[OUTROS] = quantos.get(OUTROS, 0) + quantos.pop(k)
    ordem = sorted(pago, key=lambda k: (k in (OUTROS, SEM), k == SEM, -pago[k]))
    cota = leis.COTA_DAS_EMENDAS
    return Tabela(
        id="emendas-por-partido",
        titulo="Emendas individuais pagas, por partido do autor",
        subtitulo=f"{ano}, com restos de anos anteriores",
        colunas=["R$ milhões", "Autores", "R$ milhões por autor"],
        linhas=[
            LinhaTabela(
                rotulo=k,
                valores=[round(pago[k] / 1e6), quantos[k], round(pago[k] / quantos[k] / 1e6)],
                unidade="",
                casas=0,
            )
            for k in ordem
        ],
        fonte=f"{cgu_emendas.FONTE}; {parlamentares.FONTE}; {cota.referencia}; cálculo próprio",
        nota=(
            "Partido atual ou o último do parlamentar, não o da época. Senador tem cota maior "
            "que deputado."
        ),
    )
