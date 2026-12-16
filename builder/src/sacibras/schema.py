"""O contrato entre o builder e o site: os JSONs de `web/public/data/`.

O site não sabe nada de economia: ele desenha o que estes modelos declaram. Todo número leva
unidade, casas decimais, data de referência e fonte. `web/src/tipos.ts` espelha este arquivo.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from sacibras import licencas
from sacibras.tipos import Periodicidade, Ponto

Procedencia = Literal["oficial", "mercado", "calculado"]
"""oficial: publicado pelo órgão; mercado: preço ou consenso (Focus); calculado: cálculo próprio
sobre dados oficiais, com o método na nota."""

Papel = Literal["realizado", "consenso", "previsao", "referencia"]


class Modelo(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Serie(Modelo):
    id: str
    nome: str
    pontos: list[tuple[date, float | None]]
    papel: Papel = "realizado"
    tracejado_desde: date | None = None
    """Daqui em diante a própria fonte chama de projeção (o WEO do FMI): a linha segue,
    tracejada."""


class Faixa(Modelo):
    """Uma banda (intervalo da meta, faixa de erro) entre `inferior` e `superior`."""

    nome: str
    pontos: list[tuple[date, float, float]]


class Intervalo(Modelo):
    """Barras de erro: em cada data, de `inferior` a `superior`, em volta da série `serie`.

    Desenho (Caio, 14/11/2026, "não gostei da barra azul"): traço fino em tinta neutra com
    as pontas marcadas; `meio`, quando há, é a parte grossa (a faixa de 50 %)."""

    nome: str
    serie: str
    pontos: list[tuple[date, float, float]]
    meio: list[tuple[date, float, float]] = []
    nome_meio: str = ""


class LinhaRef(Modelo):
    valor: float
    rotulo: str


class Piramide(Modelo):
    """A pirâmide etária: pessoas por sexo e grupo de idade, um ano escolhido em lista.

    `homens[i][k]` é o grupo `grupos[k]` no ano `anos[i]`, em mil pessoas."""

    grupos: list[str]
    """Do mais novo ao mais velho: "0 a 4", "5 a 9"… "90 ou mais"."""
    anos: list[int]
    homens: list[list[float]]
    mulheres: list[list[float]]
    ano_inicial: int
    """O ano que abre escolhido (o corrente)."""
    ano_contorno: int
    """O ano desenhado só em contorno, para comparar (o primeiro da série)."""
    primeiro_ano_projetado: int
    """Do ano em diante é projeção da fonte."""


class EixoDispersao(Modelo):
    nome: str
    unidade: str
    casas: int = 1


class PontoDispersao(Modelo):
    chave: str
    """ISO3 do país (ou sigla da UF)."""
    nome: str
    x: float
    y: float


class Dispersao(Modelo):
    """Um ponto por país: uma métrica em cada eixo. O Brasil (BRA) sai em destaque."""

    eixo_x: EixoDispersao
    eixo_y: EixoDispersao
    pontos: list[PontoDispersao]
    correlacao: float | None = None
    destaque: str = "BRA"
    """A chave do ponto em verde. Com um ponto por ano (Phillips, Okun), o ano mais novo."""
    nome_destaque: str = "Brasil"
    nome_outros: str = "Outros países"
    coluna: str = "País"
    """O nome da primeira coluna da tabela (e a ordem: fora de "País", pela chave)."""
    rotular_todos: bool = False
    """Escreve o nome ao lado de cada ponto (poucos pontos: os anos)."""


class VarianteGrafico(Modelo):
    """Outra métrica do mesmo gráfico, que a pessoa escolhe na lista "Métrica" (Caio,
    19/11/2026, no teste de estresse: *"veja o efeito sobre outras métricas tb, coloque o
    parâmetro pra mudar a métrica no gráfico mesmo"*). Troca as séries, a unidade e a nota;
    o resto do gráfico fica."""

    id: str
    rotulo: str
    titulo: str
    unidade: str
    casas: int = 1
    periodicidade: Periodicidade
    series: list[Serie]
    linhas: list[LinhaRef] = Field(default_factory=list)
    nota: str = ""
    fonte: str = ""
    """Quando a métrica vem de outra fonte (o PIB, o IPCA); vazio, vale a do gráfico."""
    intervalos: list[Intervalo] | None = None
    """As barras de erro desta métrica; `None`, valem as do gráfico."""


class Grafico(Modelo):
    id: str
    titulo: str
    subtitulo: str = ""
    tipo: Literal["linha", "area", "barras", "empilhado", "degrau", "curva"] = "linha"
    total: str = ""
    """No empilhado: o id da série que é a soma das barras (o IPCA de 12 meses sobre as
    contribuições dos grupos). O site a desenha como linha em tinta neutra, por cima."""
    unidade: str
    casas: int = 1
    periodicidade: Periodicidade
    series: list[Serie]
    faixa: Faixa | None = None
    intervalos: list[Intervalo] = Field(default_factory=list)
    linhas: list[LinhaRef] = Field(default_factory=list)
    marcas_y: list[LinhaRef] = Field(default_factory=list)
    """Eixo vertical com nome em vez de número (a nota de crédito: 0 = "BBB−/Baa3")."""
    eixo: Literal["tempo", "meses"] = "tempo"
    """"meses": o eixo horizontal conta meses de uma marca (o primeiro corte da Selic), não
    datas. As datas dos pontos vêm de `modelos.selic.mes_relativo` (jan/2000 é o mês 0) e o
    site escreve "mês k"; não há janela de anos."""
    marco: str = ""
    """No eixo "meses", o nome do mês zero ("mês do primeiro corte"). Com `rotulos_x`, o nome
    do eixo (a primeira coluna do CSV: "décimo de renda")."""
    rotulos_x: list[str] = Field(default_factory=list)
    """No eixo "meses", o nome de cada ponto no lugar de "mês k": o ponto k (`mes_relativo`)
    leva `rotulos_x[k]`. É um eixo de categorias (os décimos de renda); o eixo escreve a
    primeira palavra ("1º"), a dica e o CSV, o nome inteiro."""
    janela_anos: float | None = None
    """Quanto de história abre na tela (o resto fica atrás do botão "máx")."""
    manchete: str = ""
    """O que o gráfico mostra hoje, em uma frase (`manchetes.py`); a tela a põe sob o título."""
    fonte: str
    nota: str = ""
    """O método em uma frase, quando há cálculo próprio ou previsão."""
    largura: Literal["meia", "inteira"] = "meia"
    piramide: Piramide | None = None
    """Com ela, o site desenha a pirâmide etária no lugar das séries."""
    dispersao: Dispersao | None = None
    """Com ela, o site desenha um ponto por país no lugar das séries."""
    secao: str = ""
    """O assunto de onde o gráfico veio: só na página inicial, para o elo "abrir"."""
    variantes: list[VarianteGrafico] = Field(default_factory=list)
    """Outras métricas do gráfico, na lista "Métrica"; a primeira opção é o próprio gráfico."""
    alternativas: list[Grafico] = Field(default_factory=list)
    """Outros gráficos parecidos no mesmo lugar, na lista "Gráfico" (Caio, 19/11/2026:
    *"vamos usar o artifício de colocar parâmetros para gráficos parecidos, assim mudando o
    parâmetro muda o gráfico ou tabela, podendo acrescentar informações ao site sem ter que
    excluir coisas"*). Quem junta é `organizacao.aplicar`, pelas `juntos` de cada parte; este
    abre primeiro e é o principal."""
    rotulo_opcao: str = ""
    """O nome curto do gráfico na lista; vazio, vale o título."""
    rotulo_variantes: str = "Métrica"
    """O nome da lista das variantes ("Ver em", quando a troca é só de unidade)."""
    escolher_series: bool = False
    """A pessoa liga e desliga cada série que não é de consenso (Caio, 19/11/2026: *"deixe
    tbm escolher qual teste mostrar, se todos ou só alguns"*)."""
    sem_download: str = ""
    """Por que não há CSV nem PNG: a fonte cita dado privado cujos termos vedam reproduzir
    (`licencas.py`). Sai sozinho da `fonte`; não se escreve à mão."""

    @model_validator(mode="after")
    def _licenca(self) -> Grafico:
        self.sem_download = licencas.sem_download(self.fonte)
        return self


class Meta(Modelo):
    """A meta oficial com que o número se compara (a de inflação, do CMN)."""

    centro: float
    inferior: float
    superior: float
    norma: str


class AoVivo(Modelo):
    """De onde o navegador busca o ponto mais recente do número (fontes com CORS aberto).

    O JSON do builder é o piso: se a busca falhar ou não trouxer data mais nova, fica o
    número do builder."""

    tipo: Literal["sgs", "sidra"]
    codigo: int | None = None
    """Código da série no SGS."""
    caminho: str = ""
    """Caminho da consulta no SIDRA (`t/5932/n1/all/v/6562/p/last%201/c11255/90707`)."""
    escala: float = 1.0
    """Multiplica o valor da fonte (para pôr na unidade do cartão)."""


class Cartao(Modelo):
    id: str
    rotulo: str
    valor: float
    unidade: str
    casas: int = 1
    referencia: date
    periodicidade: Periodicidade
    detalhe: str = ""
    texto: str = ""
    """Mostrado no lugar do número quando o resultado é um nome (a nota de crédito: "BB")."""
    anterior: float | None = None
    anterior_rotulo: str = ""
    fonte: str
    procedencia: Procedencia = "oficial"
    mini: list[tuple[date, float]] = Field(default_factory=list)
    secao: str = ""
    """Âncora da seção em que o número é explicado."""
    meta: Meta | None = None
    ao_vivo: AoVivo | None = None


class LinhaTabela(Modelo):
    rotulo: str
    valores: list[float | None]
    unidade: str
    casas: int = 1
    fonte: str = ""
    textos: list[str] = Field(default_factory=list)
    """Quando há, as células da linha são estes textos (uma linha do tempo, um quadro de
    regras) e `valores` fica vazio."""
    grupo: str = ""
    """O bloco da linha ("Quem comprou"): a tela põe o nome numa linha de título quando o
    grupo muda."""


class VisaoTabela(Modelo):
    """Um período da tabela que a pessoa escolhe na lista (um trimestre, um ano)."""

    rotulo: str
    """O nome na lista: "2º tri/2026", "2025"."""
    grupo: str = ""
    """Onde ele fica na lista ("Trimestres", "Anos")."""
    subtitulo: str = ""
    colunas: list[str]
    linhas: list[LinhaTabela]


class Tabela(Modelo):
    id: str
    titulo: str
    subtitulo: str = ""
    colunas: list[str]
    linhas: list[LinhaTabela]
    fonte: str
    nota: str = ""
    visoes: list[VisaoTabela] = Field(default_factory=list)
    """Com elas, a tela abre a primeira e põe uma lista para escolher o período (Caio,
    15/11/2026: o PIB por componente "com parâmetro pra indicar [...] qual trimestre ou qual
    ano"); `colunas` e `linhas` repetem a primeira, para a busca e para quem não lê as visões."""
    rotulo_visoes: str = ""
    alternativas: list[Tabela] = Field(default_factory=list)
    """Outras tabelas parecidas no mesmo lugar, na lista "Tabela" (como `Grafico.alternativas`)."""
    rotulo_opcao: str = ""
    """O nome curto da tabela na lista; vazio, vale o título."""
    vista: Literal["", "tabela"] = ""
    """"tabela": abre como tabela, sem a lista "Ver como" (`web/src/tabela-vistas.ts`); vazio,
    abre na primeira outra forma de ver que cabe (barras, evolução, mapa)."""


class SimuladorDivida(Modelo):
    """A linha de base da dinâmica da dívida; o navegador refaz a conta com os controles.

    d₊₁ = d · (1 + juro) / ((1 + crescimento) · (1 + inflação)) − primário, tudo em %.
    """

    ano_inicial: int
    divida_inicial: float
    anos: list[int]
    juro: list[float]
    crescimento: list[float]
    inflacao: list[float]
    primario: list[float]
    focus_divida: list[float | None]
    realizado: list[tuple[date, float]]
    fonte: str
    nota: str


class CenarioDaLDO(Modelo):
    """Um botão do simulador: onde ele põe os três controles, em pp contra o projeto."""

    rotulo: str
    crescimento: float
    juro: float
    primario: float


class AjusteDaProposta(Modelo):
    """O botão de deslizar de uma proposta: o efeito e a série valem no `padrao` e mudam na
    proporção de `(valor − zero) / (padrao − zero)`."""

    rotulo: str
    formato: str
    """O valor escolhido ao lado do nome, com "{v}" no lugar do número."""
    minimo: float
    maximo: float
    passo: float
    padrao: float
    zero: float = 0.0


class PropostaDoPrimario(Modelo):
    """Uma escolha do simulador do primário: o efeito em 2027, em R$ bi (positivo melhora)."""

    id: str
    nome: str
    grupo: str
    efeito: float
    faixa: tuple[float, float] | None = None
    permanente: bool
    """Se vale também depois de 2030 (o mínimo e o que fica para sempre)."""
    conta: str
    propria: bool = False
    fonte: str
    quando: str = ""
    """Como o efeito anda no tempo, em poucas palavras ("todo ano", "só em 2027")."""
    serie: list[float] = []
    """O efeito em cada ano de `EquilibrioDoPrimario.anos`, em % do PIB."""
    ajuste: AjusteDaProposta | None = None
    ver: Elo | None = None
    """A peça do site sobre o mesmo gasto."""
    explica: str = ""
    """O que a proposta é, em palavras simples."""
    lado: Literal["receita", "gasto"] = "gasto"
    """Se melhora o primário com mais imposto ("receita") ou com menos gasto ("gasto")."""


class GrupoDoPrimario(Modelo):
    """Um grupo de propostas do simulador do primário e o que ele é, em palavras simples."""

    nome: str
    explica: str


class PartidaDoPrimario(Modelo):
    """Um ponto de partida do simulador do primário: o primário efetivo de 2027 de alguém."""

    rotulo: str
    valor: float
    """R$ bi."""
    trajetoria: list[float] = []
    """O primário sem as propostas em cada ano de `EquilibrioDoPrimario.anos` (% do PIB)."""
    explica: str = ""
    """De onde vem a partida, em palavras simples."""


class EquilibrioDoPrimario(Modelo):
    """Equilibre o primário de 2027 (Caio, 13/12/2026: *"colocar uma simulação pra balancear
    o primário, onde a pessoa escolhe algumas propostas e isso afeta o déficit"*). A pessoa
    parte do primário efetivo do projeto do orçamento (ou da IFI), marca propostas e vê onde
    o resultado fica contra a meta e contra o primário que para a dívida."""

    ano: int
    pib: float
    """PIB nominal do ano no projeto do orçamento (R$ bi)."""
    partidas: list[PartidaDoPrimario]
    desconto_meta: float
    """O que a meta deixa descontar (R$ bi): primário para a meta menos o efetivo."""
    meta: float
    meta_piso: float
    estabiliza: float
    """O primário que para a dívida no ano (% do PIB, do governo)."""
    propostas: list[PropostaDoPrimario]
    grupos: list[GrupoDoPrimario] = []
    """Os grupos das propostas, na ordem da tela, com o que cada um é."""
    anos: list[int] = []
    """Os anos do gráfico ao longo do tempo (o primeiro é `ano`)."""
    requerido: list[float] = []
    """O primário que para a dívida em cada ano, pelo anexo de metas do governo (% do PIB)."""
    focus_primario: list[float | None] = []
    """A mediana do Focus para o primário em cada ano de `anos` (% do PIB), onde o Focus
    pergunta. É o do setor público consolidado, não só o do Governo Central, por isso vai como
    referência, não como partida (Caio, 14/12/2026: *"acho que temos a trajetória esperada do
    focus, nao temos? Ou a nossa estimativa"*)."""
    fonte: str
    nota: str


class SimuladorLDO(Modelo):
    """A dívida bruta com as metas do projeto da LDO, e o que a pessoa muda (Caio,
    25/11/2026: *"deixe um simulador pra pessoa ir mudando os números e vendo como isso
    afeta a meta"*). A linha de base é a do governo; o navegador refaz, ano a ano,

    dívida = anterior × (1 + juro) ÷ ((1 + crescimento) × (1 + deflator)) − primário + sobra

    com os três controles somados ao que o projeto supõe."""

    projeto: str
    """O nome do projeto e o aviso de que não é lei, para a tela."""
    ano_inicial: int
    divida_inicial: float
    anos: list[int]
    juro: list[float]
    crescimento: list[float]
    deflator: list[float]
    primario: list[float]
    """O primário do projeto antes dos descontos, com o dos estados e municípios."""
    sobra: list[float]
    meta: list[float | None]
    """A meta de cada ano (indicativa depois do primeiro); None onde o projeto não tem."""
    governo_divida: list[float]
    focus_divida: list[float | None]
    realizado: list[tuple[date, float]]
    erro_da_historia: tuple[float, float, float]
    """Quanto o primário ficou abaixo da meta da LDO: menor, média e maior da faixa de 90 %."""
    cenarios: list[CenarioDaLDO]
    fonte: str
    nota: str
    equilibrio: EquilibrioDoPrimario | None = None
    """O simulador das propostas para o primário do primeiro ano (fica na mesma parte)."""


class SimuladorSelic(Modelo):
    """O que o Banco Central estima que muda quando a Selic fica diferente por um ano.

    Tudo aqui é número publicado pelo BC para 1 pp de Selic (`relatorios.py`); o navegador
    só multiplica pelo tamanho da mudança escolhida e põe ao lado do que o Focus espera."""

    ano: int
    """O ano do exercício: a Selic diferente durante os quatro trimestres dele."""
    focus_selic: float | None
    focus_ipca: float | None
    focus_dolar: float | None
    focus_divida: float | None
    meta: Meta | None
    trimestres: list[date]
    """O trimestre zero (o último antes do ano) e os 16 seguintes."""
    selic_caminho: list[float]
    """O desvio da Selic em cada trimestre, para 1 pp: um ano inteiro e a volta."""
    ipca_agregado: list[float]
    """pp no IPCA acumulado em quatro trimestres, por 1 pp de Selic: modelo agregado."""
    ipca_desagregado: list[float]
    ipca_faixa_menor: list[float]
    """A ponta de menos efeito da faixa de 90 % do BC, por trimestre e por 1 pp."""
    ipca_faixa_maior: list[float]
    faixa_do_ipca: str
    """De onde é a faixa, numa frase curta ("faixa de 90 % do BC, versão de dez/2021")."""
    dolar_por_pp: float
    """% no dólar por 1 pp de Selic."""
    dolar_por_pp_faixa: tuple[float, float]
    divida_por_pp_de_selic: float
    """pp do PIB na dívida bruta por 1 pp de Selic mantido por 12 meses."""
    divida_por_1_de_dolar: float
    divida_por_pp_de_precos: float
    pib_em_reais: float | None
    """PIB de 12 meses, em R$ bilhões: para dizer os pontos do PIB em reais."""
    erro_focus_ipca: float | None = None
    """Quanto o Focus desta época costuma errar o IPCA do ano seguinte, em pp."""
    erro_focus_dolar: float | None = None
    """O mesmo para o dólar do fim do ano seguinte, em %."""
    erro_focus_divida: float | None = None
    """O mesmo para a dívida bruta, em pp do PIB."""
    erro_focus_desde: int | None = None
    fonte: str
    nota: str
    como_ler: str


class TipoDeCompra(Modelo):
    """Um tipo de compra na reforma do consumo: quanto da alíquota cheia paga e quanto volta."""

    id: str
    rotulo: str
    """Curto, para caber na lista suspensa do celular."""
    descricao: str
    paga: float
    """% da alíquota cheia que este tipo de compra paga (100, 70, 40 ou 0)."""
    volta_cbs: float
    """% da CBS devolvida à família de baixa renda."""
    volta_ibs: float
    norma: str


class EtapaDaReforma(Modelo):
    """Um trecho da transição: as alíquotas cheias que valem nele."""

    id: str
    rotulo: str
    cbs: float | None
    """% sobre o valor; None quando ainda não há número (o controle da alíquota decide)."""
    ibs: float | None
    devolve_ibs: bool
    """Se a devolução do IBS à baixa renda já vale nesta etapa."""
    aviso: str
    """O que mais se paga nesta etapa e fica fora da conta."""


class MarcaDeAliquota(Modelo):
    valor: float
    rotulo: str


class ComparadorSalario(Modelo):
    """O salário mínimo contra a inflação no período que a pessoa escolhe (Caio, 15/11/2026:
    "um parâmetro na tabela [...] para colocar outros períodos" e, no gráfico, "o salário
    mínimo inicial ajustado pela inflação"). Só dado oficial: o navegador divide e multiplica."""

    meses: list[tuple[date, float, float]]
    """(mês, salário mínimo em R$ da época, nível do IPCA no fim do mês; o primeiro é 1)."""
    prazos: list[int]
    """Os prazos fixos da tabela, em anos, contados do último mês."""
    fonte: str
    nota: str


class SimuladorReforma(Modelo):
    """Quanto de IBS e CBS vai numa compra. Tudo aqui é lei lida ou conta oficial; o navegador
    multiplica o valor da compra pela alíquota e pela fração que o tipo de compra paga."""

    tipos: list[TipoDeCompra]
    etapas: list[EtapaDaReforma]
    etapa_inicial: str
    aliquota: float
    """A alíquota cheia (IBS + CBS) em que o controle abre: a conta oficial mais recente."""
    aliquota_minima: float
    """A ponta de baixo da faixa: o teto que a lei manda perseguir."""
    aliquota_maxima: float
    parte_do_ibs: float
    """A parte da alíquota cheia que é IBS (0 a 1), pela conta do Comitê Gestor."""
    marcas: list[MarcaDeAliquota]
    fonte: str
    nota: str
    como_ler: str


class Alerta(Modelo):
    """Um indicador do painel de alerta: o valor de hoje na régua da própria história.

    Não é previsão de crise: diz só em que parte da história o indicador esteve melhor."""

    id: str
    grupo: str
    """O título do grupo em que aparece: "Contas públicas", "Câmbio e contas externas"…"""
    nome: str
    valor: float
    unidade: str
    casas: int = 1
    referencia: date
    periodicidade: Periodicidade
    pior_quando: Literal["alto", "baixo"]
    pior_que: float
    """% das observações desde `desde` em que o indicador esteve em situação melhor."""
    minimo: float
    maximo: float
    mediana: float
    desde: date
    limite: LinhaRef | None = None
    """O limite oficial, quando existe (o teto da meta de inflação)."""
    fonte: str
    procedencia: Procedencia = "oficial"
    significa: str = ""
    """O que o indicador mede, em palavras de todo dia (`alertas.EXPLICACOES`)."""
    por_que: str = ""
    """Por que ele é um sinal de alerta."""
    pode_levar: str = ""
    """No que costuma dar quando piora (o caminho que a história mostrou, não previsão)."""
    ha_um_ano: float | None = None
    """O valor de um ano antes, para a vista "o que mudou em um ano"."""
    ha_um_ano_em: date | None = None
    pior_que_ha_um_ano: float | None = None
    """Onde o valor de um ano antes fica na régua de toda a história (mesmo corte de hoje)."""


class Elo(Modelo):
    """Um atalho para outra tela do painel ("#juros/efeito"), com o nome e uma frase."""

    endereco: str
    titulo: str
    resumo: str = ""


class Historia(Modelo):
    """A história de uma parte dos Dados, em três frases curtas (`historias.py`): por que o dado
    está ali (fixa), o que ele mostra agora e o efeito (as duas escritas a partir do dado)."""

    por_que: str
    agora: str
    efeito: str = ""


class Subcategoria(Modelo):
    """Uma parte do assunto ("Núcleos e o ritmo", na Inflação): o que abre junto, numa tela só.

    As listas guardam os ids dos cartões, gráficos e tabelas do próprio assunto, na ordem em
    que aparecem. `extras` são as peças próprias que o assunto traz fora dessas listas."""

    id: str
    titulo: str
    resumo: str = ""
    """Uma frase: o que a pessoa acha aqui dentro."""
    cartoes: list[str] = Field(default_factory=list)
    graficos: list[str] = Field(default_factory=list)
    tabelas: list[str] = Field(default_factory=list)
    extras: list[
        Literal[
            "simulador",
            "simulador-selic",
            "simulador-reforma",
            "simulador-ldo",
            "equilibrio-primario",
            "alertas",
            "salario-minimo",
            "fichas-estatais",
            "fichas-estaduais",
        ]
    ] = Field(default_factory=list)
    veja: list[Elo] = Field(default_factory=list)
    """Atalhos para partes de outros assuntos que tratam do mesmo ("Veja também")."""
    historia: Historia | None = None
    """Por que o dado está aqui, o que ele mostra agora e o efeito (`historias.py`)."""


class Divulgado(Modelo):
    """Um número que saiu, contra a última mediana do Focus antes dele (`saiu.py`)."""

    id: str
    nome: str
    secao: str
    referencia: date
    periodo: str
    """O período em palavras: "out/2026", "3º tri/2026", "reunião de 04/11/2026"."""
    nota: str = ""
    """O que o número é, em duas ou três palavras: "no mês", "contra um ano antes"."""
    valor: float
    unidade: str
    casas: int = 1
    esperado: float | None = None
    esperado_em: date | None = None
    """O dia da coleta do Focus."""
    surpresa: float | None = None
    """O que saiu menos o esperado, em pontos, já nas casas em que o número é publicado."""
    erro_de_costume: float | None = None
    """A média do erro absoluto do Focus nas `divulgacoes` anteriores, em pontos."""
    divulgacoes: int = 0
    saiu_em: date | None = None
    """O dia da divulgação quando se sabe (o Copom); senão a coleta do Focus, da véspera.
    Serve à ordem, não vai à tela como data de divulgação."""
    fonte: str


class FichaEstatal(Modelo):
    """Uma estatal federal por dentro (Caio, 25/11/2026: *"abra por estatal um dashboard [...]
    histórico de performance, receita ou prejuízo e outras métricas relevantes"*): quatro
    números, um gráfico com os outros atrás da lista e a tabela de todos os anos."""

    id: str
    nome: str
    """O nome de todo dia ("Correios"); `nome_completo`, o da Sest."""
    nome_completo: str
    setor: str
    descricao: str
    """Uma linha: dependente ou não, ministério, ano de criação."""
    cartoes: list[Cartao]
    grafico: Grafico
    tabela: Tabela


class FichasEstatais(Modelo):
    fichas: list[FichaEstatal]
    primeira: str
    """O id da ficha que abre primeiro."""
    gerado_em: datetime


class Secao(Modelo):
    id: str
    titulo: str
    resumo: str = ""
    subcategorias: list[Subcategoria] = Field(default_factory=list)
    """Vazia: o assunto abre inteiro, numa tela só (como antes)."""
    cartoes: list[Cartao] = Field(default_factory=list)
    graficos: list[Grafico] = Field(default_factory=list)
    tabelas: list[Tabela] = Field(default_factory=list)
    simulador: SimuladorDivida | None = None
    simulador_selic: SimuladorSelic | None = None
    simulador_reforma: SimuladorReforma | None = None
    simulador_ldo: SimuladorLDO | None = None
    salario_minimo: ComparadorSalario | None = None
    arquivo_estatais: str = ""
    """Contas públicas › Estatais: o arquivo das fichas de cada empresa (`FichasEstatais`),
    lido só quando a pessoa abre a parte; vazio, a tela não mostra a ficha."""
    arquivo_estaduais: str = ""
    """O mesmo para as estatais dos estados, lido só quando a pessoa abre a caixa delas."""
    alertas: list[Alerta] = Field(default_factory=list)
    saiu: list[Divulgado] = Field(default_factory=list)
    """Só no resumo: o que saiu por último, contra o Focus."""
    gerado_em: datetime


# ------------------------------------------------------------------ Brasil no mundo


class Pais(Modelo):
    iso3: str
    nome: str
    grupo: Literal["america_latina", "avancados", "emergentes", "agregado"]


class MetricaMundo(Modelo):
    id: str
    nome: str
    descricao: str = ""
    unidade: str
    casas: int = 1
    maior_e_melhor: bool | None = None
    fonte: str
    anos: list[int]
    primeiro_ano_projetado: int | None = None
    """Do ano em diante os números são projeção da fonte (o FMI marca por país; aqui vai o
    primeiro ano em que algum país é projeção)."""
    valores: dict[str, list[float | None]]
    """{iso3: um valor por ano de `anos`}."""
    estimativas: dict[str, list[str | None]] = Field(default_factory=dict)
    """{iso3: um marcador por ano de `anos`} onde a fonte mistura pesquisa e estimativa:
    None é dado do ano, "projecao" e "nowcast" são estimativa da fonte."""


class GrupoMundo(Modelo):
    """Um grupo de países do FMI (hierarquia oficial H_WEO_COUNTRIES), para abrir por país."""

    iso3: str
    """Código do grupo no WEO: G001 Mundo, G110 Avançados, G200 Emergentes, G205 América
    Latina e Caribe, G163 Zona do euro…"""
    nome: str
    membros: list[str]
    """Os países (ISO3), sem os subgrupos, como a hierarquia do FMI os lista."""


class Mundo(Modelo):
    id: Literal["mundo"] = "mundo"
    titulo: str
    resumo: str
    paises: list[Pais]
    metricas: list[MetricaMundo]
    ano_corrente: int
    edicao: str
    """De qual edição vêm as projeções, ex. 'World Economic Outlook, outubro de 2026'."""
    grupos: list[GrupoMundo] = Field(default_factory=list)
    nomes: dict[str, str] = Field(default_factory=dict)
    """{ISO3: nome em português} de todos os países que aparecem em algum grupo."""
    arquivo_paises: str = ""
    """O JSON com as métricas de todos os países (MundoPaises), lido só quando a pessoa abre
    um grupo."""
    gerado_em: datetime


class MundoPaises(Modelo):
    """As mesmas métricas do `Mundo`, para todos os países dos grupos, em menos anos."""

    id: Literal["mundo-paises"] = "mundo-paises"
    metricas: list[MetricaMundo]
    gerado_em: datetime


# ------------------------------------------------------------------ estados


class UF(Modelo):
    sigla: str
    nome: str
    regiao: Literal["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]


class PeriodoDaMetrica(Modelo):
    """Uma métrica dos estados em outro período (um trimestre anterior)."""

    referencia: str
    valores: dict[str, float | None]
    brasil: float | None = None
    intervalos: dict[str, tuple[float, float]] = Field(default_factory=dict)
    nota: str = ""
    """A frase do período, que a tela põe antes da descrição da métrica."""
    estimados: list[str] = Field(default_factory=list)
    """As UFs que, neste período, saem pela regra da região (o ponto vazado)."""


class MetricaEstados(Modelo):
    id: str
    nome: str
    descricao: str = ""
    unidade: str
    casas: int = 1
    referencia: str
    """O período do dado, escrito: "2º quadrimestre de 2026", "3º tri/2026", "2023"."""
    maior_e_melhor: bool | None = None
    fonte: str
    valores: dict[str, float | None]
    """{sigla da UF: valor}."""
    brasil: float | None = None
    """O número do país (ou a soma/média dos estados), quando a fonte o dá."""
    limites: list[LinhaRef] = Field(default_factory=list)
    """Linhas de referência que a própria fonte publica (ex.: o limite que consta do RGF)."""
    grupo: str = ""
    """O assunto da métrica ("Economia", "Trabalho e renda"…): junta as opções na lista e as
    colunas na tabela completa."""
    intervalos: dict[str, tuple[float, float]] = Field(default_factory=dict)
    """Só em previsão: {sigla: (de, até)}, a faixa onde o número oficial costuma cair."""
    estimados: list[str] = Field(default_factory=list)
    """UFs cujo valor é estimativa por regra nossa (a tela marca o ponto e diz no mapa)."""
    como_ler: str = ""
    """A faixa de erro em palavras de todo dia, quando há `intervalos`."""
    anuais: dict[str, dict[int, float]] = Field(default_factory=dict)
    """Só no crescimento do PIB: {sigla ou "BR": {ano: índice de volume}}. A tela calcula o
    crescimento na janela que a pessoa escolhe (Caio, 14/11/2026: "deixe a pessoa escolher a
    janela")."""
    ano_previsto: int | None = None
    """O primeiro ano de `anuais` que é prévia nossa (o IBC-R encadeado), não número do IBGE."""
    marcas: list[LinhaRef] = Field(default_factory=list)
    """Quando o resultado é um nome (a nota CAPAG): o nome de cada valor. A tela escreve o
    nome no lugar do número."""
    conferencia: str = ""
    """O cálculo próprio comparado com número oficial de outra fonte, em uma frase (o PIB
    trimestral dos estados contra os institutos estaduais que o publicam)."""
    periodos: list[PeriodoDaMetrica] = Field(default_factory=list)
    """A mesma métrica em cada período que a fonte tem, do mais novo ao mais antigo (o
    primeiro repete `valores`). A tela põe a lista com o nome de `nome_periodo` (Caio,
    15/11/2026: "conseguir escolher a data em outras métricas além do crescimento do PIB")."""
    nome_periodo: str = ""
    """O nome da lista dos períodos: "Trimestre", "Ano", "Mês"."""


class HistoricoEstado(Modelo):
    """Uma conta do estado no fim de cada ano (RGF do 3º quadrimestre, RREO do 6º bimestre)."""

    id: str
    titulo: str
    unidade: str
    casas: int = 1
    pontos: dict[int, float]
    """{ano: valor}."""
    fonte: str
    nota: str = ""
    linhas: list[LinhaRef] = Field(default_factory=list)
    """Os limites da lei, quando há."""


class Fatia(Modelo):
    nome: str
    valor: float
    """Na unidade do bloco (R$ milhões, salvo dito)."""


class BlocoDeConta(Modelo):
    """Uma conta do estado aberta em partes: de onde vem a receita, para onde vai a despesa,
    do que é feita a dívida."""

    id: str
    titulo: str
    descricao: str = ""
    unidade: str = "R$ milhões"
    referencia: str
    """O período escrito: "2025", "jan–ago/2026", "2º quadrimestre de 2026"."""
    fonte: str
    fatias: list[Fatia]
    total: float | None = None
    """O total da conta, quando a soma das fatias não é o total (sobra "outras")."""
    compara: bool = True
    """Com a média dos estados ao lado. Não quando as partes mudam de um estado para o outro
    (os produtos e os países das exportações)."""


class ContasEstado(Modelo):
    uf: str
    nome: str
    blocos: list[BlocoDeConta]
    numeros: list[Cartao] = Field(default_factory=list)
    """Os números soltos do estado (investimento % da RCL, dívida com a União…)."""
    historico: list[HistoricoEstado] = Field(default_factory=list)
    """Pessoal, dívida, primário e previdência no fim de cada ano."""
    piramide: Piramide | None = None
    """A pirâmide etária do estado (projeção do IBGE), alguns anos de 2000 a 2070."""
    fonte_piramide: str = ""


class EstadosContas(Modelo):
    """As contas de cada UF, lidas só quando a pessoa abre um estado."""

    id: Literal["estados-contas"] = "estados-contas"
    contas: dict[str, ContasEstado]
    historico_brasil: dict[str, dict[int, float]] = Field(default_factory=dict)
    """{id do histórico: {ano: a soma dos estados}}: a linha "Todos os estados" ao lado."""
    gerado_em: datetime


class Capitais(Modelo):
    """As contas das capitais contra os limites da lei, em Estados › Perto dos limites."""

    nomes: dict[str, str]
    """{sigla da UF: nome da capital}. Brasília fica de fora: o DF não tem relatório municipal."""
    metricas: list[MetricaEstados]
    """Pessoal, dívida e primário, com os valores pela sigla da UF da capital."""


class Estados(Modelo):
    id: Literal["estados"] = "estados"
    titulo: str
    resumo: str
    ufs: list[UF]
    metricas: list[MetricaEstados]
    arquivo_contas: str = ""
    """O JSON com `EstadosContas`, quando houver."""
    subcategorias: list[Subcategoria] = Field(default_factory=list)
    """As partes da tela (`organizacao.PARTES_ESTADOS`): o site monta cada uma sozinha."""
    capitais: Capitais | None = None
    gerado_em: datetime


# ------------------------------------------------------------------ índice


class EstadoFonte(Modelo):
    fonte: str
    ok: bool
    detalhe: str = ""


class ItemSubcategoria(Modelo):
    id: str
    titulo: str


class BlocoPergunta(Modelo):
    """Uma explicação dentro de uma pergunta: a frase, os números e o gráfico que a medem."""

    titulo: str
    texto: str
    numeros: list[Cartao] = Field(default_factory=list)
    grafico: Grafico | None = None
    tabela: Tabela | None = None
    assunto: str
    assunto_titulo: str = ""
    elo: str
    """Onde a peça mora nos Dados: "#juros/g-selic-trajetoria"."""


class Pergunta(Modelo):
    id: str
    titulo: str
    resposta: str
    numeros: list[Cartao] = Field(default_factory=list)
    blocos: list[BlocoPergunta]
    conclusao: str = ""
    """Juntando as peças: o que a história contada torna mais provável."""


class Perguntas(Modelo):
    """O arquivo `perguntas.json` (`perguntas.py`)."""

    perguntas: list[Pergunta]
    gerado_em: datetime


class ItemPergunta(Modelo):
    """A pergunta no `painel.json`, para a entrada e o menu, que não baixam as peças."""

    id: str
    titulo: str
    resposta: str
    tema: str = ""
    """O nome do tema ("Preços e juros"): a tela agrupa as perguntas por ele."""


class ItemSecao(Modelo):
    id: str
    titulo: str
    arquivo: str
    subcategorias: list[ItemSubcategoria] = Field(default_factory=list)
    """Para o menu lateral, que não baixa a seção."""
    resumo: str = ""
    """A manchete do assunto, para o cartão da página inicial (que não baixa a seção)."""
    ok: bool
    erro: str = ""
    mantidos: list[str] = Field(default_factory=list)
    """O que veio da rodada anterior porque uma fonte da seção falhou nesta (ids)."""


class Categoria(Modelo):
    """Um grupo de assuntos no menu e na entrada ("Preços, juros e crédito")."""

    id: str
    titulo: str
    secoes: list[str]


class Painel(Modelo):
    gerado_em: datetime
    secoes: list[ItemSecao]
    categorias: list[Categoria] = Field(default_factory=list)
    perguntas: list[ItemPergunta] = Field(default_factory=list)
    antigos: dict[str, str] = Field(default_factory=dict)
    """Endereço de assunto que deixou de existir → o assunto em que ele entrou."""
    fontes: list[EstadoFonte] = Field(default_factory=list)


def pontos(serie: list[Ponto], casas: int = 4) -> list[tuple[date, float | None]]:
    return [(d, round(v, casas)) for d, v in serie]


def achatar_graficos(lista: list[Grafico]) -> list[Grafico]:
    """Cada gráfico e as alternativas dele, todos no mesmo nível (busca, perguntas, rodada
    anterior)."""
    return [x for g in lista for x in (g, *g.alternativas)]


def achatar_tabelas(lista: list[Tabela]) -> list[Tabela]:
    return [x for t in lista for x in (t, *t.alternativas)]
