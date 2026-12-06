from datetime import date, datetime

from sacibras import historias, organizacao
from sacibras.schema import Cartao, Grafico, Meta, Secao, Serie, Subcategoria

DADOS = ("atividade", "trabalho", "inflacao", "juros", "fiscal", "impostos", "externo")
DADOS += ("longo-prazo", "riscos")


def test_toda_parte_dos_dados_tem_historia_e_nada_sobra() -> None:
    partes = {(s, p.id) for s in DADOS for p in organizacao.PARTES[s]}
    assert set(historias.ROTEIROS) == partes


def test_por_que_e_curto() -> None:
    for chave, r in historias.ROTEIROS.items():
        assert len(r.por_que) <= 110, chave
        assert r.por_que.endswith("."), chave


def _ipca(valor: float, *, com_um_ano: bool = True) -> Cartao:
    mini = [(date(2025, 10, 1), 5.2)] if com_um_ano else []
    mini += [(date(2026, m, 1), 4.8) for m in range(1, 10)]
    return Cartao(
        id="ipca-12m",
        rotulo="IPCA em 12 meses",
        valor=valor,
        unidade="%",
        casas=2,
        referencia=date(2026, 10, 1),
        periodicidade="M",
        fonte="IBGE",
        mini=mini,
        meta=Meta(centro=3.0, inferior=1.5, superior=4.5, norma="Resolução CMN"),
    )


def _secao(cartoes: list[Cartao], graficos: list[Grafico] | None = None) -> Secao:
    return Secao(
        id="inflacao",
        titulo="Inflação",
        subcategorias=[
            Subcategoria(id="ipca", titulo="IPCA e a meta", cartoes=["ipca-12m"], graficos=["g"])
        ],
        cartoes=cartoes,
        graficos=graficos or [],
        gerado_em=datetime(2026, 12, 6),
    )


def test_o_texto_segue_o_dado() -> None:
    acima = _secao([_ipca(4.63)])
    historias.aplicar(acima)
    h = acima.subcategorias[0].historia
    assert h is not None
    assert "4,63 %" in h.agora and "acima do teto" in h.agora
    assert h.efeito.startswith("Acima do teto")

    perto = _secao([_ipca(3.1)])
    historias.aplicar(perto)
    h = perto.subcategorias[0].historia
    assert h is not None
    assert "dentro do intervalo" in h.agora
    assert "baixar a Selic" in h.efeito


def test_um_ano_antes_vem_da_miniatura() -> None:
    x = historias.Contexto(_secao([_ipca(4.63)]))
    assert x.contra_um_ano("ipca-12m") == "abaixo dos 5,20 % de um ano antes"
    assert historias.Contexto(_secao([_ipca(4.63, com_um_ano=False)])).antes("ipca-12m") is None


def test_sem_o_cartao_vale_a_frase_do_grafico() -> None:
    g = Grafico(
        id="g",
        titulo="IPCA",
        unidade="%",
        periodicidade="M",
        series=[Serie(id="s", nome="IPCA", pontos=[(date(2026, 10, 1), 4.6)])],
        fonte="IBGE",
        manchete="IPCA, out/2026: 4,6 %.",
    )
    secao = _secao([], [g])
    historias.aplicar(secao)
    h = secao.subcategorias[0].historia
    assert h is not None
    assert h.agora == "IPCA, out/2026: 4,6 %."
    assert h.efeito == ""  # o efeito depende do cartão que faltou
