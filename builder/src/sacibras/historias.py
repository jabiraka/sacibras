"""A história de cada parte dos Dados, em três frases curtas (Caio, 06/12/2026: *"vamos contar
histórias também na apresentação de dados [...] explicar pq o dado está ali, qual o efeito, oq
ele nos mostra, deixe automático pro texto refletir oq o dado mostra, mas textos curtos e
explicativos"*).

- **Por que está aqui**: fixa, uma frase sobre o que o dado mede e por que importa.
- **O que mostra agora**: escrita pelo builder a partir dos cartões da parte (o valor, a data,
  a comparação com um ano antes ou com a meta, o maior ou o menor em anos).
- **O efeito**: o que isso costuma causar, escolhido pelo dado (a inflação acima do teto dá
  uma frase; dentro da meta, outra). Segue os três degraus do CLAUDE.md: conta e regra se
  afirmam; mecanismo de livro-texto vai com "tende a" ou "costuma"; o que é disputado se diz
  disputado. Sem número que o painel não tem.

Cada frase é uma função do contexto. Se um cartão faltar (fonte fora do ar), a frase que
depende dele some e as outras ficam; sem "agora", vale a frase do primeiro gráfico da parte.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import timedelta

from sacibras.manchetes import _com_unidade, _numero
from sacibras.schema import Cartao, Historia, Secao, achatar_graficos
from sacibras.secoes.base import periodo

ANOS_PARA_SER_RECORDE = 3
MAXIMO_DE_LETRAS = 230
"""Cada frase cabe em duas linhas da tela larga (texto curto, Caio, 25/11/2026)."""


class Contexto:
    """Os cartões e gráficos da seção, com as contas que as frases usam."""

    def __init__(self, secao: Secao) -> None:
        self.cartoes = {c.id: c for c in secao.cartoes}
        self.graficos = {g.id: g for g in achatar_graficos(secao.graficos)}

    def c(self, id: str) -> Cartao:
        return self.cartoes[id]

    def v(self, id: str) -> float:
        return self.c(id).valor

    def n(self, id: str, *, curta: bool = False, sem_sinal: bool = False) -> str:
        """O valor do cartão como a tela o escreve: "4,63 %", "R$ 3.812", "83,7 % do PIB"."""
        c = self.c(id)
        if c.texto:
            return c.texto
        valor = abs(c.valor) if sem_sinal else c.valor
        return _com_unidade(valor, c.unidade, c.casas, curta=curta)

    def num(self, valor: float, casas: int = 1) -> str:
        return _numero(valor, casas)

    def quando(self, id: str) -> str:
        c = self.c(id)
        return periodo(c.referencia, c.periodicidade)

    def ano(self, id: str) -> int:
        return self.c(id).referencia.year

    def antes(self, id: str) -> float | None:
        """O valor de um ano antes, pela miniatura do cartão."""
        c = self.c(id)
        if c.periodicidade == "A":
            passados = [v for d, v in c.mini if d.year == c.referencia.year - 1]
            return passados[-1] if passados else None
        alvo = c.referencia - timedelta(days=365)
        perto = [(abs((d - alvo).days), v) for d, v in c.mini]
        if not perto:
            return None
        dias, valor = min(perto)
        return valor if dias <= 70 else None

    def contra_um_ano(self, id: str) -> str:
        """ "acima dos 5,4 % de um ano antes", ou "" sem o valor de antes."""
        c = self.c(id)
        antes = self.antes(id)
        if antes is None:
            return ""
        era = _com_unidade(antes, c.unidade, c.casas, curta=True)
        quando = "do ano anterior" if c.periodicidade == "A" else "de um ano antes"
        if round(antes, c.casas) == round(c.valor, c.casas):
            return f"o mesmo nível {quando}"
        lado = "acima" if c.valor > antes else "abaixo"
        return f"{lado} dos {era} {quando}"

    def direcao(self, id: str, folga: float = 0.0) -> int:
        """1 se subiu em um ano mais que a folga, −1 se caiu, 0 se ficou ou não se sabe."""
        antes = self.antes(id)
        if antes is None:
            return 0
        d = self.v(id) - antes
        return 0 if abs(d) <= folga else (1 if d > 0 else -1)

    def posicao(self, id: str) -> float | None:
        """Em que fração da miniatura o valor de hoje fica (0 = o menor, 1 = o maior)."""
        c = self.c(id)
        valores = [v for _, v in c.mini]
        if len(valores) < 8:
            return None
        return sum(1 for v in valores if v < c.valor) / len(valores)

    def recorde(self, id: str) -> str:
        """ "o menor desde 2012", se o valor de hoje não era visto há pelo menos três anos."""
        c = self.c(id)
        pontos = [(d, round(v, c.casas)) for d, v in c.mini if d < c.referencia]
        if len(pontos) < 8:
            return ""
        v = round(c.valor, c.casas)
        prazo = 365 * ANOS_PARA_SER_RECORDE
        for palavra, alem in (
            ("maior", [d for d, x in pontos if x >= v]),
            ("menor", [d for d, x in pontos if x <= v]),
        ):
            if not alem and (c.referencia - pontos[0][0]).days >= prazo:
                # a miniatura é só a janela recente: não se sabe do que veio antes dela
                anos = (c.referencia - pontos[0][0]).days // 365
                return f"o {palavra} em pelo menos {anos} anos"
            if alem and (c.referencia - alem[-1]).days >= prazo:
                return f"o {palavra} desde {alem[-1].year}"
        return ""

    def manchete(self, id: str) -> str:
        return self.graficos[id].manchete


def _numero_no_texto(texto: str, rotulo: str) -> float | None:
    """O número depois de `rotulo` num detalhe de cartão ("emergentes: 8,6 %" → 8.6)."""
    m = re.search(re.escape(rotulo) + r"\s*:?\s*(−?-?[\d.]+,?\d*)", texto)
    if not m:
        return None
    return float(m.group(1).replace(".", "").replace(",", ".").replace("−", "-"))


def _juntar(*partes: str) -> str:
    """Junta trechos com vírgula, sem os vazios."""
    return ", ".join(p for p in partes if p)


Frase = Callable[[Contexto], str]


@dataclass(frozen=True)
class Roteiro:
    por_que: str
    agora: Frase
    efeito: Frase


# ------------------------------------------------------------------ Atividade


def _pib_agora(x: Contexto) -> str:
    verbo = "caiu" if x.v("pib-tt") < 0 else "cresceu"
    return (
        f"No {x.quando('pib-tt')}, o PIB {verbo} {x.n('pib-tt', sem_sinal=True)} contra o "
        f"trimestre anterior; em quatro trimestres, cresceu {x.n('pib-4t')}."
    )


def _pib_efeito(x: Contexto) -> str:
    if x.v("pib-tt") < 0:
        return (
            "Um trimestre de queda não é recessão; se a demanda privada seguir fraca "
            f"({x.n('demanda-privada')} em um ano), emprego e arrecadação tendem a sentir depois."
        )
    return (
        "Crescimento sustenta emprego e arrecadação; acima do que a economia aguenta por "
        "muito tempo, tende a pressionar a inflação."
    )


def _mes_agora(x: Contexto) -> str:
    return (
        f"No último mês, indústria {x.n('industria', curta=True)}, varejo "
        f"{x.n('varejo', curta=True)} e serviços {x.n('servicos', curta=True)}; "
        f"o IBC-Br soma {x.n('ibcbr', curta=True)} em 12 meses."
    )


def _mes_efeito(x: Contexto) -> str:
    caindo = sum(1 for id in ("industria", "varejo", "servicos") if x.v(id) < 0)
    if caindo >= 2:
        return "A maioria caiu no mês. Um mês só engana; se repetir, sinaliza PIB mais fraco."
    return "A maioria subiu no mês. Um mês só engana; se repetir, sinaliza PIB mais firme."


def _inv_agora(x: Contexto) -> str:
    c = x.c("investimento-brasil-fmi")
    emergentes = _numero_no_texto(c.detalhe, "emergentes")
    lado = (
        f"; pelo FMI, {x.n('investimento-brasil-fmi', curta=True)} em "
        f"{x.ano('investimento-brasil-fmi')}, contra {x.num(emergentes)} % nos emergentes"
        if emergentes is not None
        else ""
    )
    return (
        f"O Brasil investe {x.n('taxa-investimento')} e poupa {x.n('taxa-poupanca', curta=True)}"
        f"{lado}."
    )


def _inv_efeito(x: Contexto) -> str:
    falta = x.v("taxa-investimento") - x.v("taxa-poupanca")
    if falta > 0:
        return (
            f"Investe {x.num(falta)} pp do PIB a mais do que poupa: a diferença vem de fora. "
            "Investir pouco tende a limitar o crescimento dos próximos anos."
        )
    return "Poupa tanto quanto investe; investir pouco tende a limitar o crescimento adiante."


# ------------------------------------------------------------------ Trabalho


def _desemprego_agora(x: Contexto) -> str:
    return (
        f"A desocupação está em {x.n('desocupacao')} no trimestre até "
        f"{x.quando('desocupacao')}, "
        + _juntar(x.recorde("desocupacao"), x.contra_um_ano("desocupacao"))
        + "."
    )


def _desemprego_efeito(x: Contexto) -> str:
    p = x.posicao("desocupacao")
    if p is not None and p <= 0.2:
        return (
            "Mercado apertado tende a puxar os salários: ajuda a renda e pode pressionar a "
            "inflação de serviços."
        )
    if p is not None and p >= 0.8:
        return "Desemprego alto segura salários e consumo, e alivia a inflação."
    return "Nem apertado nem folgado para a própria história recente."


def _carteira_agora(x: Contexto) -> str:
    return (
        f"Em 12 meses, o saldo foi de {x.n('emprego-formal')} empregos com carteira; a "
        f"informalidade está em {x.n('informalidade')}, "
        + (x.contra_um_ano("informalidade") or x.quando("informalidade"))
        + "."
    )


def _carteira_efeito(x: Contexto) -> str:
    d = x.direcao("informalidade", 0.2)
    if d < 0:
        return "Menos informalidade é mais gente com direitos e contribuindo para o INSS."
    if d > 0:
        return "Mais informalidade é mais gente sem direitos e menos contribuição ao INSS."
    return "Com a informalidade parada, quase 4 em cada 10 ocupados seguem sem carteira."


def _renda_agora(x: Contexto) -> str:
    alta = _numero_no_texto(x.c("rendimento").detalhe, "em um ano")
    lado = ""
    if alta is not None:
        lado = f", {x.num(abs(alta))} % {'mais' if alta >= 0 else 'menos'} que um ano antes"
    return (
        f"O rendimento médio, descontada a inflação, é {x.n('rendimento')}{lado}; a massa de "
        f"salários soma {x.n('massa')} por mês."
    )


def _renda_efeito(x: Contexto) -> str:
    if x.direcao("rendimento", 0) > 0:
        return (
            "Renda real subindo sustenta o consumo; se sobe mais que a produtividade, "
            "tende a pressionar os preços de serviços."
        )
    return "Renda real parada ou caindo segura o consumo das famílias."


def _pobreza_agora(x: Contexto) -> str:
    return (
        f"Em {x.ano('pobreza')}, {x.n('pobreza')} estavam abaixo da linha de pobreza e "
        f"{x.n('extrema-pobreza', curta=True)} na extrema; os 10 % mais ricos ficam com "
        f"{x.n('fatia-10-ricos')}."
    )


def _pobreza_efeito(x: Contexto) -> str:
    d = x.direcao("pobreza", 0.3)
    lado = {1: "subiu", -1: "caiu", 0: "ficou parecida"}[d]
    return (
        f"A pobreza {lado} contra o ano anterior. Renda do trabalho e transferências "
        "(Bolsa Família, BPC) costumam ser as alavancas."
    )


def _topo_agora(x: Contexto) -> str:
    return (
        f"O 1 % mais rico fica com {x.n('fatia-1-rico')} ({x.ano('fatia-1-rico')}); o Gini, "
        f"de 0 a 1 (maior é mais desigual), está em {x.n('gini')}."
    )


def _topo_efeito(x: Contexto) -> str:
    return (
        "Se a desigualdade freia o crescimento é disputado, e estes dados não decidem; "
        "eles mostram quem fica com a renda e quanto imposto paga."
    )


# ------------------------------------------------------------------ Inflação


def _meta(x: Contexto) -> tuple[float, float, float]:
    m = x.c("ipca-12m").meta
    if m is None:
        raise KeyError("meta")
    return m.centro, m.inferior, m.superior


def _ipca_agora(x: Contexto) -> str:
    centro, lo, hi = _meta(x)
    v = x.v("ipca-12m")
    lado = "acima do teto" if v > hi else "abaixo do piso" if v < lo else "dentro do intervalo"
    return (
        f"O IPCA de 12 meses está em {x.n('ipca-12m')} ({x.quando('ipca-12m')}), {lado} da "
        f"meta ({x.num(centro)} %, de {x.num(lo)} a {x.num(hi)} %)."
    )


def _ipca_efeito(x: Contexto) -> str:
    centro, _, hi = _meta(x)
    v = x.v("ipca-12m")
    if v > hi:
        return (
            "Acima do teto, o BC tende a manter o juro alto: o crédito fica caro e a "
            "economia esfria."
        )
    if v > centro + 0.25:
        return "Dentro do intervalo, mas acima do centro: o BC ainda tende à cautela no juro."
    return "Perto ou abaixo do centro, há espaço para o BC baixar a Selic."


def _nucleos_agora(x: Contexto) -> str:
    return (
        f"A média dos núcleos sobe {x.n('nucleos-12m')} em 12 meses e "
        f"{x.n('nucleos-3m')} no ritmo dos últimos 3 meses (anualizado)."
    )


def _nucleos_efeito(x: Contexto) -> str:
    d = x.v("nucleos-3m") - x.v("nucleos-12m")
    if d < -0.3:
        return "O ritmo recente abaixo do de 12 meses sugere inflação perdendo força adiante."
    if d > 0.3:
        return "O ritmo recente acima do de 12 meses sugere pressão voltando."
    return "Ritmo recente e de 12 meses parecidos: a tendência está estável."


def _grupos_agora(x: Contexto) -> str:
    return (
        f"Os serviços sobem {x.n('servicos-12m')} em 12 meses, contra "
        f"{x.n('ipca-12m')} do IPCA inteiro."
    )


def _grupos_efeito(x: Contexto) -> str:
    if x.v("servicos-12m") > x.v("ipca-12m"):
        return (
            "Serviços dependem mais de salário e demoram a ceder: inflação puxada por "
            "eles tende a durar mais."
        )
    return "Com serviços abaixo do índice, a pressão vem de bens e alimentos, que mudam rápido."


def _focus_agora(x: Contexto) -> str:
    c = x.c("focus-ipca")
    ano = re.search(r"\d{4}", c.rotulo)
    alvo = f" de {ano.group(0)}" if ano else ""
    centro, _, _ = _meta(x)
    return (
        f"O mercado (Focus) espera {x.n('focus-ipca')} para o IPCA{alvo}, contra o centro "
        f"da meta de {x.num(centro)} %."
    )


def _focus_efeito(x: Contexto) -> str:
    centro, _, hi = _meta(x)
    v = x.v("focus-ipca")
    if v > hi:
        return "Expectativa acima do teto obriga o BC a manter o juro alto por mais tempo."
    if v > centro + 0.5:
        return "Expectativa acima do centro faz o BC ser mais cauteloso para cortar o juro."
    return "Expectativa perto do centro facilita o trabalho do BC."


# ------------------------------------------------------------------ Juros e crédito


def _selic_agora(x: Contexto) -> str:
    rec = x.recorde("juro-real-ex-post")
    return (
        f"A Selic está em {x.n('selic-meta')}; descontada a inflação esperada, o juro real é "
        f"{x.n('juro-real-ex-ante')}" + (f" (o já realizado é {rec})" if rec else "") + "."
    )


def _selic_efeito(x: Contexto) -> str:
    p = x.posicao("juro-real-ex-post")
    if p is not None and p >= 0.7:
        return (
            "Juro real alto freia crédito e consumo para trazer a inflação à meta, e "
            "encarece a dívida pública."
        )
    return "Juro real mais baixo estimula crédito e consumo, e alivia a conta da dívida."


def _efeito_agora(x: Contexto) -> str:
    return (
        f"Pelas contas do BC, 1 pp a mais de Selic muda o IPCA em "
        f"{x.n('selic-efeito-ipca')} em um ano, o dólar em {x.n('selic-efeito-dolar')} e a "
        f"dívida bruta em +{x.n('selic-efeito-divida')}."
    )


def _efeito_efeito(x: Contexto) -> str:
    return (
        "O efeito por ponto é pequeno e leva meses: por isso os ciclos de juro são longos, "
        "e a dívida paga juro maior enquanto isso."
    )


def _curva_agora(x: Contexto) -> str:
    return (
        f"O título prefixado paga {x.n('prefixado')}; a inflação embutida nos títulos "
        f"fica {x.n('inflacao-implicita-focus')} acima da que o Focus espera."
    )


def _curva_efeito(x: Contexto) -> str:
    if x.v("inflacao-implicita-focus") > 0.5:
        return (
            "O mercado cobra a mais pelo risco de inflação e de juro: isso encarece a "
            "dívida e o crédito de prazo longo."
        )
    return "Títulos e Focus perto um do outro: pouco prêmio pelo risco de inflação."


def _credito_agora(x: Contexto) -> str:
    return (
        f"O juro médio do crédito é {x.n('credito-taxa')} e a inadimplência, "
        f"{x.n('inadimplencia')}, "
        + (x.contra_um_ano("inadimplencia") or x.quando("inadimplencia"))
        + "."
    )


def _credito_efeito(x: Contexto) -> str:
    d = x.direcao("inadimplencia", 0.2)
    if d > 0:
        return "Mais calote faz os bancos emprestarem menos e mais caro."
    if d < 0:
        return "Menos calote dá folga aos bancos para emprestar."
    return "Com o calote estável, o custo do crédito segue a Selic."


def _familias_agora(x: Contexto) -> str:
    rec = x.recorde("comprometimento")
    return (
        f"As famílias usam {x.n('comprometimento', curta=True)} da renda do mês para pagar "
        "parcelas" + (f", {rec}" if rec else "") + f"; devem {x.n('endividamento', curta=True)}"
        " da renda de um ano."
    )


def _familias_efeito(x: Contexto) -> str:
    p = x.posicao("comprometimento")
    if p is not None and p >= 0.7:
        return (
            "Com tanto da renda presa em parcelas, sobra menos para consumir, mesmo se o juro cair."
        )
    return "Parcelas mais leves deixam espaço para o consumo crescer."


# ------------------------------------------------------------------ Contas públicas


def _divida_agora(x: Contexto) -> str:
    return (
        f"A dívida bruta está em {x.n('dbgg')}, "
        + (x.contra_um_ano("dbgg") or x.quando("dbgg"))
        + f"; o juro médio que ela paga é {x.n('juro-implicito')}."
    )


def _divida_efeito(x: Contexto) -> str:
    if x.direcao("dbgg", 0.5) > 0:
        return "Dívida subindo com juro alto: os juros crescem e tomam espaço de outros gastos."
    return "A dívida parou de subir em um ano; com juro alto, ela pesa mesmo parada."


def _resultado_agora(x: Contexto) -> str:
    tipo = "déficit" if x.v("primario") < 0 else "superávit"
    return (
        f"Em 12 meses, o setor público teve {tipo} primário de "
        f"{x.n('primario', sem_sinal=True)} e juros por competência de "
        f"{x.n('juros-divida', curta=True)} do PIB: o déficit total é "
        f"{x.n('nominal', sem_sinal=True, curta=True)} do PIB."
    )


def _resultado_efeito(x: Contexto) -> str:
    if x.v("primario") < 0:
        return "Com déficit primário, a dívida cresce mesmo antes dos juros; com eles, cresce mais."
    return "Superávit primário ajuda, mas só segura a dívida se cobrir o juro acima do crescimento."


def _gasto_agora(x: Contexto) -> str:
    return (
        f"O Governo Central gasta {x.n('despesa-gc')} em 12 meses; só "
        f"{x.n('discricionaria-parte', curta=True)} da despesa é discricionária, a que a lei "
        "não amarra."
    )


def _gasto_efeito(x: Contexto) -> str:
    return (
        "Com tão pouco gasto livre, ajustar a despesa passa por mudar regras (Previdência, "
        "pisos), não só cortar o resto."
    )


def _servidores_agora(x: Contexto) -> str:
    c = x.c("folha-ativos-pib")
    mediana = _numero_no_texto(c.detalhe, "emergentes")
    lado = f", contra {x.num(mediana)} % na mediana dos emergentes" if mediana else ""
    ano = x.ano("folha-ativos-pib")
    return f"Os servidores na ativa custam {x.n('folha-ativos-pib')} ({ano}){lado}."


def _servidores_efeito(x: Contexto) -> str:
    return (
        "Folha é gasto de todo ano e difícil de baixar; o servidor ganha mais na média, mas "
        "tem mais escola, e estes dados não separam quanto vem daí."
    )


def _estatais_agora(x: Contexto) -> str:
    saldo = x.v("estatais-saldo")
    lado = "a favor da União" if saldo >= 0 else "contra a União"
    return (
        f"Em {x.ano('estatais-saldo')}, os dividendos menos o que a União pôs nas estatais "
        f"deram {x.n('estatais-saldo', sem_sinal=True)} {lado}."
    )


def _estatais_efeito(x: Contexto) -> str:
    return (
        "O dividendo oscila com o lucro das grandes; a subvenção às dependentes, como os "
        "hospitais, é gasto de todo ano."
    )


# ------------------------------------------------------------------ Impostos


def _arrecadacao_agora(x: Contexto) -> str:
    return (
        f"A União arrecadou {x.n('arrecadacao-12m')} em 12 meses, "
        f"{x.n('arrecadacao-real', curta=True)} a mais que nos 12 anteriores, já sem a "
        f"inflação ({x.n('arrecadacao-pib')})."
    )


def _arrecadacao_efeito(x: Contexto) -> str:
    v = x.v("arrecadacao-real")
    if v > 2:
        return "Arrecadação crescendo acima da economia ajuda a fechar o déficit sem cortar gasto."
    if v < 0:
        return "Arrecadação caindo em termos reais abre o déficit, se o gasto não cair junto."
    return "Arrecadação crescendo perto da economia: o déficit depende do gasto."


def _carga_agora(x: Contexto) -> str:
    c = x.c("carga-tributaria")
    ocde = _numero_no_texto(c.detalhe, "OCDE")
    lado = f" (média da OCDE: {x.num(ocde)} %)" if ocde else ""
    return (
        f"A carga tributária é {x.n('carga-tributaria')} em {x.ano('carga-tributaria')}{lado}, "
        f"e {x.n('carga-consumo', curta=True)} dela cai sobre o consumo."
    )


def _carga_efeito(x: Contexto) -> str:
    if "imposto-decimos" not in x.cartoes:
        return (
            "Imposto sobre o consumo pesa mais, em proporção, para quem ganha pouco, que gasta "
            "quase toda a renda."
        )
    c = x.c("imposto-decimos")
    ricos = _numero_no_texto(c.detalhe, "mais ricos")
    lado = f", e os mais ricos, {x.num(ricos)} %" if ricos is not None else ""
    return (
        f"O consumo pesa embaixo e o IR, em cima: somando tudo, os 10 % mais pobres pagam "
        f"{x.n('imposto-decimos', curta=True)} da renda{lado} (cálculo próprio)."
    )


def _reforma_agora(x: Contexto) -> str:
    return (
        f"A CBS deve começar em {x.n('reforma-cbs-2027')} em 2027; a alíquota cheia de 2033, "
        f"somando IBS e CBS, fica em {x.n('reforma-aliquota-cheia')} pela conta mais recente."
    )


def _reforma_efeito(x: Contexto) -> str:
    return (
        "A lei manda arrecadar o mesmo de antes: cada setor com desconto empurra a "
        "alíquota cheia para cima."
    )


def _isencoes_agora(x: Contexto) -> str:
    return (
        f"Em {x.ano('gasto-tributario')}, a União deixou de cobrar {x.n('gasto-tributario')} "
        f"em isenções; o Simples e o MEI respondem por {x.n('simples-custo')}."
    )


def _isencoes_efeito(x: Contexto) -> str:
    return (
        "Isenção é gasto por outra porta: cada uma pede imposto maior de quem não a tem, "
        "corte em outro lugar ou mais dívida."
    )


def _esferas_agora(x: Contexto) -> str:
    return (
        f"A União arrecada {x.n('carga-uniao', curta=True)} da carga, os estados "
        f"{x.n('carga-estados', curta=True)} e os municípios {x.n('carga-municipios', curta=True)}"
        f"; a União repassa {x.n('repasses-uniao')} sem destino amarrado."
    )


def _esferas_efeito(x: Contexto) -> str:
    return (
        "Quem gasta muitas vezes não é quem cobra o imposto; quanto isso afrouxa o controle "
        "do gasto é disputado."
    )


# ------------------------------------------------------------------ Exterior


def _cc_agora(x: Contexto) -> str:
    cc = x.v("transacoes-correntes")
    tipo = "déficit" if cc < 0 else "superávit"
    return (
        f"O {tipo} em conta corrente é {x.n('transacoes-correntes', sem_sinal=True)} em 12 "
        f"meses, e as reservas somam {x.n('reservas')}."
    )


def _cc_efeito(x: Contexto) -> str:
    cc = x.v("transacoes-correntes")
    ide = _numero_no_texto(x.c("transacoes-correntes").detalhe, "investimento direto")
    if cc >= 0:
        return "Com superávit, o país não depende de dinheiro de fora para fechar as contas."
    if ide is not None and ide >= abs(cc):
        return (
            f"O investimento direto ({x.num(ide)} % do PIB) cobre o déficit: dinheiro que fica, "
            "menos arriscado que aplicação de curto prazo."
        )
    return "O déficit passa do investimento direto: depende de dinheiro que sai rápido."


def _comercio_agora(x: Contexto) -> str:
    return (
        f"O saldo comercial é {x.n('balanca')} em 12 meses; commodities são "
        f"{x.n('commodities-exportacoes', curta=True)} das exportações "
        f"({x.c('commodities-exportacoes').detalhe})."
    )


def _comercio_efeito(x: Contexto) -> str:
    return (
        "Com tanta commodity, saldo e câmbio sobem e descem com o preço do petróleo, da "
        "soja e do minério lá fora."
    )


def _parceiros_agora(x: Contexto) -> str:
    return (
        f"A China compra {x.n('china-exportacoes', curta=True)} do que o Brasil vende "
        f"({x.c('china-exportacoes').detalhe})."
    )


def _parceiros_efeito(x: Contexto) -> str:
    return "Uma China mais fraca chega aqui pelas vendas e pelo preço das commodities."


def _cambio_agora(x: Contexto) -> str:
    ano = _numero_no_texto(x.c("dolar").detalhe, "no ano")
    lado = ""
    if ano is not None:
        lado = f", {'alta' if ano >= 0 else 'queda'} de {x.num(abs(ano))} % no ano"
    return f"O dólar está em {x.n('dolar')} ({x.quando('dolar')}){lado}."


def _cambio_efeito(x: Contexto) -> str:
    ano = _numero_no_texto(x.c("dolar").detalhe, "no ano")
    if ano is not None and ano > 0:
        return "Dólar mais caro encarece importados e tende a pressionar a inflação meses depois."
    return "Dólar mais barato barateia importados e tende a ajudar a inflação."


# ------------------------------------------------------------------ Longo prazo


def _populacao_agora(x: Contexto) -> str:
    return (
        f"Com {x.n('fecundidade', curta=True)} filhos por mulher, abaixo dos 2,1 que repõem a "
        f"população, quem tem de 15 a 64 anos {x.c('populacao-15-64').detalhe.split('; ')[-1]}."
    )


def _populacao_efeito(x: Contexto) -> str:
    return (
        "Com menos gente chegando à idade de trabalhar, crescer vai depender mais de produtividade."
    )


def _envelhecimento_agora(x: Contexto) -> str:
    return (
        f"São {x.n('idosos-por-100', curta=True)} idosos para cada 100 em idade de trabalhar, "
        f"e o déficit do INSS é {x.n('deficit-inss')} em 12 meses."
    )


def _envelhecimento_efeito(x: Contexto) -> str:
    return (
        "A Previdência é paga por quem trabalha: sem mudança de regra, o déficit cresce com "
        "o envelhecimento."
    )


def _produtividade_agora(x: Contexto) -> str:
    media = _numero_no_texto(x.c("produtividade").detalhe, "2025")
    lado = f", depois de {x.num(media, 2)} % ao ano de 2013 a 2025" if media is not None else ""
    return f"O PIB por pessoa ocupada cresceu {x.n('produtividade')} em quatro trimestres{lado}."


def _produtividade_efeito(x: Contexto) -> str:
    return (
        "No longo prazo, a renda só sobe se cada um produzir mais; parada, o crescimento "
        "depende de mais gente trabalhando, e isso está acabando."
    )


def _escola_agora(x: Contexto) -> str:
    return (
        f"O adulto tem {x.n('anos-de-estudo')} de estudo, em média, e "
        f"{x.n('analfabetismo', curta=True)} dos de 15 anos ou mais não sabem ler "
        f"({x.ano('analfabetismo')})."
    )


def _escola_efeito(x: Contexto) -> str:
    return (
        "Mais escola vem com renda maior; quanto disso é a escola, e não o resto, estes dados "
        "não separam."
    )


# ------------------------------------------------------------------ Riscos


def _alerta_agora(x: Contexto) -> str:
    c = x.c("alertas-acesos")
    return (
        f"{_numero(c.valor, 0)} {c.unidade} indicadores estão no quinto pior da própria história."
    )


def _alerta_efeito(x: Contexto) -> str:
    c = x.c("alertas-acesos")
    total = _numero_no_texto(c.unidade, "de") or 17
    if c.valor >= total / 3:
        return "Sinais acesos não preveem crise, mas dizem que a margem para um choque é menor."
    return "Poucos sinais acesos: a margem para um choque é maior que a de costume."


def _sustenta_agora(x: Contexto) -> str:
    det = x.c("primario-estabiliza").detalhe
    deficit = _numero_no_texto(det, "déficit primário de")
    hoje = f"; hoje é um déficit de {x.num(deficit, 2)} %" if deficit is not None else ""
    return (
        f"Para a dívida parar de subir com o juro e o PIB de hoje, o primário teria de ser "
        f"{x.n('primario-estabiliza')}{hoje}."
    )


def _sustenta_efeito(x: Contexto) -> str:
    v = x.v("divida-sobe-em-5-anos")
    if v >= 80:
        return (
            f"Em {x.n('divida-sobe-em-5-anos', curta=True)} dos futuros sorteados a dívida "
            "sobe até 2031: sem mudança, o mais provável é seguir subindo."
        )
    return (
        f"Em {x.n('divida-sobe-em-5-anos', curta=True)} dos futuros sorteados a dívida sobe "
        "até 2031: o rumo está em aberto."
    )


def _custo_agora(x: Contexto) -> str:
    return (
        f"Os juros pagos tomam {x.n('juros-sobre-receita', curta=True)} da receita da União, e "
        f"{x.n('vence-em-12-meses', curta=True)} da dívida vence em 12 meses."
    )


def _custo_efeito(x: Contexto) -> str:
    return (
        "Muita dívida vencendo logo deixa o governo preso ao juro do momento: numa crise, "
        "rolar fica caro."
    )


def _juridico_agora(x: Contexto) -> str:
    return (
        f"A União pode perder {x.n('acoes-perda-provavel')} em ações na Justiça, e "
        f"{_numero(x.v('estados-no-limite'), 0)} estados passam do alerta de pessoal ou dívida."
    )


def _juridico_efeito(x: Contexto) -> str:
    return "Quando viram gasto, esses riscos entram no primário e na dívida de uma vez."


def _externo_agora(x: Contexto) -> str:
    return (
        f"O juro real de 10 anos do Brasil fica {x.n('juro-real-brasil-eua')} acima do dos EUA, "
        f"e a nota de crédito é {x.n('nota-de-credito')}, abaixo do grau de investimento."
    )


def _externo_efeito(x: Contexto) -> str:
    return (
        "O prêmio é o que o investidor cobra pelo risco: mais alto, mais caros a dívida e "
        "o crédito."
    )


ROTEIROS: dict[tuple[str, str], Roteiro] = {
    ("atividade", "pib"): Roteiro(
        "O PIB soma tudo o que o país produz: é a medida mais ampla de a economia crescer.",
        _pib_agora,
        _pib_efeito,
    ),
    ("atividade", "mes-a-mes"): Roteiro(
        "Saem todo mês, antes do PIB: mostram cedo para onde a atividade vai.",
        _mes_agora,
        _mes_efeito,
    ),
    ("atividade", "investimento"): Roteiro(
        "Investimento é o que aumenta a capacidade de produzir amanhã: máquinas, obras, casas.",
        _inv_agora,
        _inv_efeito,
    ),
    ("trabalho", "desemprego"): Roteiro(
        "Diz quantos procuram trabalho e não acham: a dor mais direta de uma economia fraca.",
        _desemprego_agora,
        _desemprego_efeito,
    ),
    ("trabalho", "quem-trabalha"): Roteiro(
        "Emprego com carteira traz direitos e contribuição ao INSS; o informal, não.",
        _carteira_agora,
        _carteira_efeito,
    ),
    ("trabalho", "renda"): Roteiro(
        "A renda do trabalho, descontada a inflação, é o que sustenta o consumo das famílias.",
        _renda_agora,
        _renda_efeito,
    ),
    ("trabalho", "linha-de-pobreza"): Roteiro(
        "Mostra quantos vivem com pouco demais e como a renda se divide.",
        _pobreza_agora,
        _pobreza_efeito,
    ),
    ("trabalho", "quem-ganha-mais"): Roteiro(
        "A concentração no topo diz quem fica com a renda e quanto imposto ela paga.",
        _topo_agora,
        _topo_efeito,
    ),
    ("inflacao", "ipca"): Roteiro(
        "A inflação corrói salário e poupança; o Banco Central persegue uma meta.",
        _ipca_agora,
        _ipca_efeito,
    ),
    ("inflacao", "nucleos"): Roteiro(
        "Os núcleos tiram o que oscila muito, como comida e energia, e mostram a tendência.",
        _nucleos_agora,
        _nucleos_efeito,
    ),
    ("inflacao", "grupos"): Roteiro(
        "Separar por tipo de preço mostra de onde a inflação vem.",
        _grupos_agora,
        _grupos_efeito,
    ),
    ("inflacao", "outros-indices"): Roteiro(
        "A inflação esperada importa: quem a espera reajusta preços e salários antes.",
        _focus_agora,
        _focus_efeito,
    ),
    ("juros", "selic"): Roteiro(
        "A Selic é a arma do BC contra a inflação: guia o custo de todo o crédito.",
        _selic_agora,
        _selic_efeito,
    ),
    ("juros", "efeito"): Roteiro(
        "Mostra o que o BC estima que 1 ponto a mais de Selic faz com inflação, dólar e dívida.",
        _efeito_agora,
        _efeito_efeito,
    ),
    ("juros", "curva"): Roteiro(
        "Os títulos mostram o que o mercado cobra para emprestar ao governo por anos.",
        _curva_agora,
        _curva_efeito,
    ),
    ("juros", "volume-custo"): Roteiro(
        "O crédito leva a Selic até famílias e empresas: custo e calote mostram o aperto.",
        _credito_agora,
        _credito_efeito,
    ),
    ("juros", "familias"): Roteiro(
        "Quanto da renda vai para as parcelas limita o consumo das famílias.",
        _familias_agora,
        _familias_efeito,
    ),
    ("fiscal", "divida"): Roteiro(
        "A dívida diz quanto o governo deve; maior e mais cara, mais juro sai do orçamento.",
        _divida_agora,
        _divida_efeito,
    ),
    ("fiscal", "resultado"): Roteiro(
        "O primário diz se o governo gasta mais do que arrecada antes de pagar juros.",
        _resultado_agora,
        _resultado_efeito,
    ),
    ("fiscal", "gasto"): Roteiro(
        "Mostra para onde vai o dinheiro e quanto dele a lei já amarra.",
        _gasto_agora,
        _gasto_efeito,
    ),
    ("fiscal", "servidores"): Roteiro(
        "A folha dos servidores é um dos maiores gastos das três esferas.",
        _servidores_agora,
        _servidores_efeito,
    ),
    ("fiscal", "estatais"): Roteiro(
        "Estatais pagam dividendos ao Tesouro, mas algumas dependem dele para as contas.",
        _estatais_agora,
        _estatais_efeito,
    ),
    ("impostos", "arrecadacao"): Roteiro(
        "A arrecadação financia o governo; sobe com a economia e com mudança de regra.",
        _arrecadacao_agora,
        _arrecadacao_efeito,
    ),
    ("impostos", "carga"): Roteiro(
        "A carga diz quanto do que se produz vai em imposto, e sobre o que ele cai.",
        _carga_agora,
        _carga_efeito,
    ),
    ("impostos", "reforma"): Roteiro(
        "A reforma troca cinco tributos sobre o consumo por dois, IBS e CBS, até 2033.",
        _reforma_agora,
        _reforma_efeito,
    ),
    ("impostos", "gasto-tributario"): Roteiro(
        "Isenção também custa: é imposto que o governo deixa de cobrar.",
        _isencoes_agora,
        _isencoes_efeito,
    ),
    ("impostos", "esferas"): Roteiro(
        "Quem arrecada nem sempre é quem gasta: a União repassa a estados e municípios.",
        _esferas_agora,
        _esferas_efeito,
    ),
    ("externo", "conta-corrente"): Roteiro(
        "Mostra se o país precisa de dinheiro de fora e se tem colchão para choques.",
        _cc_agora,
        _cc_efeito,
    ),
    ("externo", "comercio"): Roteiro(
        "O que o Brasil vende e compra mostra de que preços lá fora ele depende.",
        _comercio_agora,
        _comercio_efeito,
    ),
    ("externo", "parceiros"): Roteiro(
        "Com quem se negocia mostra de quem a economia depende.",
        _parceiros_agora,
        _parceiros_efeito,
    ),
    ("externo", "cambio"): Roteiro(
        "O dólar mexe no preço dos importados, na inflação e no valor das aplicações.",
        _cambio_agora,
        _cambio_efeito,
    ),
    ("longo-prazo", "populacao"): Roteiro(
        "Quantos estão em idade de trabalhar limita quanto o país pode crescer.",
        _populacao_agora,
        _populacao_efeito,
    ),
    ("longo-prazo", "envelhecimento"): Roteiro(
        "Mais idosos por trabalhador pesa na Previdência, paga por quem trabalha.",
        _envelhecimento_agora,
        _envelhecimento_efeito,
    ),
    ("longo-prazo", "produtividade"): Roteiro(
        "Produtividade é quanto cada um produz: no longo prazo, é dela que vem a renda.",
        _produtividade_agora,
        _produtividade_efeito,
    ),
    ("longo-prazo", "escola"): Roteiro(
        "Escola é a base da produtividade e da renda de cada um.",
        _escola_agora,
        _escola_efeito,
    ),
    ("riscos", "alerta"): Roteiro(
        "Junta os sinais que, na história, apareceram antes de crises.",
        _alerta_agora,
        _alerta_efeito,
    ),
    ("riscos", "divida"): Roteiro(
        "Diz se, com o juro e o crescimento de hoje, a dívida tende a parar de subir.",
        _sustenta_agora,
        _sustenta_efeito,
    ),
    ("riscos", "custo"): Roteiro(
        "Mostra quanto a dívida custa e quanto dela precisa ser rolado logo.",
        _custo_agora,
        _custo_efeito,
    ),
    ("riscos", "juridico"): Roteiro(
        "Riscos que ainda não estão na dívida, mas podem virar gasto.",
        _juridico_agora,
        _juridico_efeito,
    ),
    ("riscos", "mercado-externo"): Roteiro(
        "O que o mundo cobra do Brasil, e se os bancos aguentam um choque.",
        _externo_agora,
        _externo_efeito,
    ),
}
"""Uma história por parte dos nove assuntos dos Dados. O Laboratório e as Previsões já dizem o
método em cada peça e ficam de fora."""


def _frase(f: Frase, x: Contexto) -> str:
    try:
        texto = f(x).strip()
    except (KeyError, ValueError, AttributeError, TypeError, ZeroDivisionError):
        return ""
    texto = re.sub(r"\s+", " ", texto).replace(" ,", ",").replace(",,", ",")
    texto = texto.replace("..", ".")
    if texto and texto[-1] not in ".!?":
        texto += "."
    return texto[0].upper() + texto[1:] if texto else ""


def aplicar(secao: Secao) -> list[str]:
    """Põe a história em cada parte que tem roteiro; devolve as frases longas (para o aviso)."""
    x = Contexto(secao)
    longas: list[str] = []
    for parte in secao.subcategorias:
        roteiro = ROTEIROS.get((secao.id, parte.id))
        if roteiro is None:
            continue
        agora = _frase(roteiro.agora, x)
        if not agora:  # sem os cartões, a frase do primeiro gráfico da parte
            agora = next(
                (x.manchete(g) for g in parte.graficos if g in x.graficos and x.manchete(g)), ""
            )
        historia = Historia(
            por_que=roteiro.por_que, agora=agora, efeito=_frase(roteiro.efeito, x) if agora else ""
        )
        for nome, texto in (("agora", historia.agora), ("efeito", historia.efeito)):
            if len(texto) > MAXIMO_DE_LETRAS:
                longas.append(f"{parte.id}.{nome} ({len(texto)})")
        parte.historia = historia
    return longas
