"""`sacibras mcp`: o painel como conector MCP (servidor stdio, sem dependência de fora).

Lê os mesmos JSONs que o site mostra (os do site no ar, ou uma pasta local com `SB_DADOS`, ou
`web/public/data/` se existir) e os entrega como ferramentas de consulta: só leitura, nada de
cálculo novo. Cada resposta leva o que o site leva: unidade, data de referência e fonte.

Protocolo: JSON-RPC 2.0, uma mensagem por linha (transporte stdio do MCP).
"""

from __future__ import annotations

import json
import os
import sys
import unicodedata
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx

from sacibras import licencas
from sacibras.anterior import SITE

VERSAO_PROTOCOLO = "2024-11-05"
LOCAL = Path(__file__).resolve().parents[3] / "web" / "public" / "data"
MAX_TEXTO = 60_000  # o que cabe numa resposta sem afogar o modelo

_cache: dict[str, Any] = {}


class ErroDeConsulta(Exception):
    """Pedido que não dá para atender; a mensagem vai ao modelo."""


# ------------------------------------------------------------------ leitura dos JSONs


def _pasta() -> Path | None:
    env = os.environ.get("SB_DADOS")
    if env:
        return Path(env)
    return LOCAL if (LOCAL / "painel.json").exists() else None


def arquivo(nome: str) -> Any:
    """Um JSON do painel (pasta local, senão o site no ar), lido uma vez por processo."""
    if nome in _cache:
        return _cache[nome]
    if "/" in nome or "\\" in nome or nome.startswith("."):
        raise ErroDeConsulta(f"arquivo inválido: {nome}")
    pasta = _pasta()
    try:
        if pasta is not None:
            dados = json.loads((pasta / nome).read_text(encoding="utf-8"))
        else:
            base = os.environ.get("SB_SITE", SITE)
            r = httpx.get(base + nome, timeout=60, follow_redirects=True)
            r.raise_for_status()
            dados = r.json()
    except (OSError, httpx.HTTPError, ValueError) as erro:
        raise ErroDeConsulta(f"não consegui ler {nome}: {erro}") from erro
    _cache[nome] = dados
    return dados


def _norm(texto: str) -> str:
    sem = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in sem if not unicodedata.combining(c))


def _secoes_com_dados() -> list[dict[str, Any]]:
    return [s for s in arquivo("painel.json")["secoes"] if s.get("ok", True)]


def _secao(id_: str) -> dict[str, Any]:
    itens = {s["id"]: s for s in arquivo("painel.json")["secoes"]}
    antigos = arquivo("painel.json").get("antigos", {})
    id_ = antigos.get(id_, id_)
    if id_ not in itens:
        raise ErroDeConsulta(f"assunto desconhecido: {id_}. Os que existem: {', '.join(itens)}")
    return arquivo(itens[id_]["arquivo"])  # type: ignore[no-any-return]


def _achatar(lista: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [x for g in lista for x in (g, *_achatar(g.get("alternativas", [])))]


def _achar(tipo: str, id_: str, assunto: str = "") -> tuple[dict[str, Any], str]:
    """O gráfico ou a tabela de id `id_` (e o assunto onde mora); `assunto` desempata."""
    ids = [assunto] if assunto else [s["id"] for s in _secoes_com_dados()]
    for sid in ids:
        sec = _secao(sid)
        for x in _achatar(sec.get(tipo, [])):
            if x["id"] == id_:
                return x, sec["id"]
    raise ErroDeConsulta(f"{tipo[:-1]} '{id_}' não encontrado; use `buscar` ou `assunto`.")


# ------------------------------------------------------------------ ferramentas


def painel(_: dict[str, Any]) -> Any:
    p = arquivo("painel.json")
    return {
        "gerado_em": p["gerado_em"],
        "assuntos": [
            {
                "id": s["id"],
                "titulo": s["titulo"],
                "resumo": s.get("resumo", ""),
                "partes": [x["id"] + ": " + x["titulo"] for x in s.get("subcategorias", [])],
                "com_dado_anterior": s.get("mantidos", []),
            }
            for s in p["secoes"]
        ],
        "fontes_com_falha": [f for f in p.get("fontes", []) if not f.get("ok", True)],
    }


def buscar(args: dict[str, Any]) -> Any:
    consulta = _norm(str(args.get("consulta", ""))).split()
    if not consulta:
        raise ErroDeConsulta("`consulta` vazia")
    limite = int(args.get("limite", 15))
    achados: list[tuple[int, dict[str, Any]]] = []
    for item in arquivo("busca.json"):
        if item.get("h", "").startswith("#pergunta"):
            continue  # a pergunta só reúne o que já está nos assuntos
        titulo = _norm(item.get("t", ""))
        resto = " ".join(_norm(item.get(k, "")) for k in ("p", "lt", "o"))
        if not all(w in titulo or w in resto for w in consulta):
            continue
        pontos = sum(3 if w in titulo else 1 for w in consulta)
        achados.append((pontos, item))
    achados.sort(key=lambda x: -x[0])
    return [
        {"titulo": i["t"], "onde": i.get("o", ""), "endereco": i.get("h", "")}
        for _, i in achados[:limite]
    ]


def _cartao(c: dict[str, Any]) -> dict[str, Any]:
    saida = {
        k: c[k]
        for k in ("id", "rotulo", "valor", "unidade", "referencia", "detalhe", "texto", "fonte")
        if c.get(k) not in (None, "")
    }
    if c.get("meta"):
        saida["meta"] = c["meta"]
    return saida


def _onde_moram() -> dict[str, str]:
    """Id do número → assunto onde ele mora (o resumo só repete os de outros assuntos)."""
    return {
        c["id"]: s["id"]
        for s in _secoes_com_dados()
        if s["id"] != "resumo"
        for c in _secao(s["id"]).get("cartoes", [])
    }


def assunto(args: dict[str, Any]) -> Any:
    sec = _secao(str(args.get("id", "")))
    cartoes = sec.get("cartoes", [])
    repetidos: dict[str, str] = {}
    if sec["id"] == "resumo":
        moram = _onde_moram()
        repetidos = {c["id"]: moram[c["id"]] for c in cartoes if c["id"] in moram}
        cartoes = [c for c in cartoes if c["id"] not in repetidos]
    return {
        "id": sec["id"],
        "titulo": sec["titulo"],
        "resumo": sec.get("resumo", ""),
        "partes": sec.get("subcategorias", []),
        "numeros": [_cartao(c) for c in cartoes],
        "numeros_no_assunto_de_origem": repetidos,
        "saiu_por_ultimo": sec.get("saiu", []),
        "graficos": [
            {"id": g["id"], "titulo": g["titulo"], "manchete": g.get("manchete", "")}
            for g in _achatar(sec.get("graficos", []))
        ],
        "tabelas": [
            {"id": t["id"], "titulo": t["titulo"]} for t in _achatar(sec.get("tabelas", []))
        ],
        "gerado_em": sec.get("gerado_em", ""),
    }


def serie(args: dict[str, Any]) -> Any:
    g, sid = _achar("graficos", str(args.get("id", "")), str(args.get("assunto", "")))
    if g.get("sem_download"):  # dado privado: na tela sim, em arquivo (e por aqui) não
        raise ErroDeConsulta(f"'{g['id']}' não sai pelo conector. {g['sem_download']}")
    desde, ate = str(args.get("desde", "")), str(args.get("ate", "9999"))
    ultimos = int(args.get("ultimos", 0 if desde else 24))
    ids = {_norm(str(x)) for x in args.get("series", [])}

    def corta(pontos: list[list[Any]]) -> list[list[Any]]:
        sel = [p for p in pontos if desde <= p[0] <= ate]
        return sel[-ultimos:] if ultimos else sel

    return {
        "id": g["id"],
        "assunto": sid,
        "titulo": g["titulo"],
        "manchete": g.get("manchete", ""),
        "unidade": g["unidade"],
        "periodicidade": g["periodicidade"],
        "fonte": g["fonte"],
        "nota": g.get("nota", ""),
        "series": [
            {
                "id": s["id"],
                "nome": s["nome"],
                "papel": s.get("papel", "realizado"),
                "pontos": corta(s["pontos"]),
            }
            for s in g["series"]
            if not ids or _norm(s["id"]) in ids or _norm(s["nome"]) in ids
        ],
        "linhas_de_referencia": g.get("linhas", []),
        "variantes": [
            {"id": v["id"], "rotulo": v["rotulo"], "unidade": v["unidade"]}
            for v in g.get("variantes", [])
        ],
    }


def tabela(args: dict[str, Any]) -> Any:
    t, sid = _achar("tabelas", str(args.get("id", "")), str(args.get("assunto", "")))
    if aviso := licencas.sem_download(t["fonte"]):  # dado privado: na tela sim, em arquivo não
        raise ErroDeConsulta(f"'{t['id']}' não sai pelo conector. {aviso}")
    return {
        "id": t["id"],
        "assunto": sid,
        "titulo": t["titulo"],
        "colunas": t["colunas"],
        "linhas": [
            {
                "rotulo": ln["rotulo"],
                "valores": ln["valores"],
                "unidade": ln["unidade"],
                "textos": ln.get("textos", []),
            }
            for ln in t["linhas"]
        ],
        "visoes": [v["rotulo"] for v in t.get("visoes", [])],
        "fonte": t["fonte"],
        "nota": t.get("nota", ""),
    }


def glossario(args: dict[str, Any]) -> Any:
    termo = _norm(str(args.get("termo", "")))
    if not termo:
        raise ErroDeConsulta("`termo` vazio")
    saida: list[dict[str, Any]] = []
    for v in arquivo("glossario.json"):
        nomes = [v["nome"], *v.get("formas", [])]
        if any(termo == _norm(n) for n in nomes):
            saida.insert(0, v)
        elif any(termo in _norm(n) for n in nomes):
            saida.append(v)
    return [{"nome": v["nome"], "definicao": v["definicao"]} for v in saida[:8]]


def alertas(_: dict[str, Any]) -> Any:
    return _secao("riscos").get("alertas", [])


# ------------------------------------------------------------------ Estados


def _ufs() -> dict[str, dict[str, str]]:
    return {u["sigla"]: u for u in arquivo("estados.json")["ufs"]}


def _metrica_estado(id_: str, capitais: bool) -> dict[str, Any]:
    est = arquivo("estados.json")
    lista = est["capitais"]["metricas"] if capitais else est["metricas"]
    for m in lista:
        if m["id"] == id_:
            return m  # type: ignore[no-any-return]
    ids = ", ".join(m["id"] for m in lista)
    raise ErroDeConsulta(f"métrica desconhecida: {id_}. As que existem: {ids}")


def _valores_do_periodo(m: dict[str, Any], periodo: str) -> dict[str, Any]:
    """Os valores da métrica no período (o mais novo, se vazio): `valores`, `brasil`, ..."""
    if not periodo:
        return m
    alvo = _norm(periodo)
    for p in m.get("periodos", []):
        if alvo in _norm(p["referencia"]):
            return p  # type: ignore[no-any-return]
    refs = ", ".join(p["referencia"] for p in m.get("periodos", [])) or "só o mais novo"
    raise ErroDeConsulta(f"período '{periodo}' não existe em {m['id']}. Há: {refs}")


def _numero(v: Any) -> Any:
    return round(v, 4) if isinstance(v, float) else v


def estados(args: dict[str, Any]) -> Any:
    est = arquivo("estados.json")
    ufs = _ufs()
    metrica = str(args.get("metrica", ""))
    uf = str(args.get("uf", "")).upper()
    periodo = str(args.get("periodo", ""))
    capitais = bool(args.get("capitais", False))
    if uf and uf not in ufs:
        raise ErroDeConsulta(f"UF desconhecida: {uf}. Use a sigla (SP, RJ...).")

    if not metrica and not uf:  # o catálogo
        return {
            "resumo": est.get("resumo", ""),
            "ufs": [u["sigla"] + ": " + u["nome"] for u in est["ufs"]],
            "metricas": [
                {
                    "id": m["id"],
                    "nome": m["nome"],
                    "grupo": m.get("grupo", ""),
                    "unidade": m["unidade"],
                    "referencia": m["referencia"],
                    "periodos": [p["referencia"] for p in m.get("periodos", [])],
                }
                for m in est["metricas"]
            ],
            "metricas_das_capitais": [
                {
                    "id": m["id"],
                    "nome": m["nome"],
                    "unidade": m["unidade"],
                    "referencia": m["referencia"],
                }
                for m in est["capitais"]["metricas"]
            ],
        }

    if not metrica:  # uma UF, o valor mais novo de cada métrica
        return {
            "uf": uf,
            "nome": ufs[uf]["nome"],
            "metricas": [
                {
                    "id": m["id"],
                    "nome": m["nome"],
                    "valor": _numero(m["valores"].get(uf)),
                    "unidade": m["unidade"],
                    "referencia": m["referencia"],
                    "brasil": _numero(m.get("brasil")),
                }
                for m in est["metricas"]
                if m["valores"].get(uf) is not None
            ],
        }

    m = _metrica_estado(metrica, capitais)
    cabecalho = {
        "id": m["id"],
        "nome": m["nome"],
        "descricao": m.get("descricao", ""),
        "unidade": m["unidade"],
        "fonte": m["fonte"],
        "maior_e_melhor": m.get("maior_e_melhor"),
        "limites": m.get("limites", []),
        "marcas": m.get("marcas", []),
        "como_ler": m.get("como_ler", ""),
        "conferencia": m.get("conferencia", ""),
    }
    if uf:  # a série de uma UF nesta métrica
        saida = {
            **cabecalho,
            "uf": uf,
            "referencia": m["referencia"],
            "valor": _numero(m["valores"].get(uf)),
            "brasil": _numero(m.get("brasil")),
            "estimado": uf in m.get("estimados", []),
            "periodos": [
                {
                    "referencia": p["referencia"],
                    "valor": _numero(p["valores"].get(uf)),
                    "brasil": _numero(p.get("brasil")),
                }
                for p in m.get("periodos", [])
            ],
        }
        if m.get("anuais", {}).get(uf):
            saida["anuais"] = m["anuais"][uf]
        if m.get("intervalos", {}).get(uf):
            saida["intervalo_de_erro"] = m["intervalos"][uf]
        return saida

    p = _valores_do_periodo(m, periodo)  # o ranking de um período
    nomes = est["capitais"]["nomes"] if capitais else {k: u["nome"] for k, u in ufs.items()}
    com = sorted(((k, v) for k, v in p["valores"].items() if v is not None), key=lambda x: -x[1])
    estimados = set(p.get("estimados", []))
    return {
        **cabecalho,
        "referencia": p["referencia"] if periodo else m["referencia"],
        "brasil": _numero(p.get("brasil")),
        "ranking": [
            {
                "uf": k,
                "nome": nomes.get(k, k),
                "valor": _numero(v),
                **({"estimado": True} if k in estimados else {}),
            }
            for k, v in com
        ],
        "sem_dado": [k for k, v in p["valores"].items() if v is None],
        "periodos": [x["referencia"] for x in m.get("periodos", [])],
    }


def estado_contas(args: dict[str, Any]) -> Any:
    uf = str(args.get("uf", "")).upper()
    contas = arquivo("estados-contas.json")
    if uf not in contas["contas"]:
        raise ErroDeConsulta(f"UF sem contas: {uf}. Use a sigla (SP, RJ...).")
    c = contas["contas"][uf]
    pedido = str(args.get("bloco", ""))
    if pedido == "piramide":
        return {"uf": uf, "fonte": c.get("fonte_piramide", ""), **c["piramide"]}
    blocos = [b for b in c["blocos"] if not pedido or b["id"] == pedido]
    if pedido and pedido not in ("numeros", "historico") and not blocos:
        ids = [*(b["id"] for b in c["blocos"]), "numeros", "historico", "piramide"]
        raise ErroDeConsulta(f"bloco desconhecido: {pedido}. Os que existem: {', '.join(ids)}")
    saida: dict[str, Any] = {"uf": uf, "nome": c["nome"]}
    if pedido in ("", "numeros"):
        # o acordo da dívida já vem em `estados` (métrica acordo_divida)
        saida["numeros"] = [_cartao(n) for n in c["numeros"] if not n["id"].endswith("_acordo")]
    if pedido in ("", "historico"):
        saida["historico_anual"] = c["historico"]
        saida["historico_brasil"] = contas["historico_brasil"]
    if pedido not in ("numeros", "historico"):
        saida["blocos"] = blocos
    if not pedido:
        saida["pirâmide_etária"] = "peça com bloco='piramide'"
    return saida


# ------------------------------------------------------------------ Estatais


def _fichas(esfera: str) -> list[dict[str, Any]]:
    if esfera not in ("federal", "estadual"):
        raise ErroDeConsulta("`esfera` é 'federal' ou 'estadual'")
    nome = "estatais.json" if esfera == "federal" else "estatais-estaduais.json"
    return arquivo(nome)["fichas"]  # type: ignore[no-any-return]


def _destaque(c: dict[str, Any]) -> dict[str, Any]:
    saida = {
        k: c[k]
        for k in ("rotulo", "valor", "unidade", "referencia", "detalhe")
        if c.get(k) or k == "valor"
    }
    if c.get("anterior") is not None:
        saida["anterior"] = c["anterior"]
        saida["ano_anterior"] = c["anterior_rotulo"]
    return saida


def estatais(args: dict[str, Any]) -> Any:
    esfera = str(args.get("esfera", "federal"))
    fichas = _fichas(esfera)
    id_ = str(args.get("id", ""))
    if id_:
        f = next((x for x in fichas if x["id"] == id_), None)
        if f is None:
            raise ErroDeConsulta(f"estatal desconhecida: {id_}. Use a lista (sem `id`).")
        t = f["tabela"]  # o gráfico e as miniaturas dos cartões repetem esta tabela
        return {
            "id": f["id"],
            "nome": f["nome_completo"],
            "setor": f["setor"],
            "descricao": f["descricao"],
            "destaques": [_destaque(c) for c in f["cartoes"]],
            "ano_a_ano": {
                "colunas": t["colunas"],
                "linhas": [
                    {"rotulo": ln["rotulo"], "valores": ln["valores"], "unidade": ln["unidade"]}
                    for ln in t["linhas"]
                ],
            },
            "fonte": f["cartoes"][0]["fonte"] if f["cartoes"] else t["fonte"],
            "nota": t.get("nota", ""),
        }
    busca = _norm(str(args.get("busca", "")))
    limite = int(args.get("limite", 60))
    achadas = [
        f
        for f in fichas
        if not busca or busca in _norm(f["nome_completo"] + " " + f["setor"] + " " + f["id"])
    ]
    return {
        "esfera": esfera,
        "total": len(achadas),
        "estatais": [
            {
                "id": f["id"],
                "nome": f["nome_completo"],
                "setor": f["setor"],
                "descricao": f["descricao"],
                "resultado": next(
                    (
                        {"valor": c["valor"], "unidade": c["unidade"], "ano": c["referencia"][:4]}
                        for c in f["cartoes"]
                        if c["rotulo"] in ("Lucro", "Prejuízo")
                    ),
                    None,
                ),
            }
            for f in achadas[:limite]
        ],
    }


# ------------------------------------------------------------------ Brasil no mundo


def _metricas_mundo() -> dict[str, dict[str, Any]]:
    """Por métrica: o arquivo dos países tem todos (2020 em diante); o principal, os 22
    países e os grupos com a história longa (2006, ou 1970 na produtividade)."""
    longos = {m["id"]: m for m in arquivo("mundo.json")["metricas"]}
    todos = {m["id"]: m for m in arquivo("mundo-paises.json")["metricas"]}
    return {i: {"todos": todos.get(i), "longo": longos.get(i)} for i in [*todos, *longos]}


def _entidade(texto: str) -> tuple[str, str]:
    """Sigla (iso3 ou código de grupo) e nome de um país ou grupo, por sigla ou nome."""
    mundo = arquivo("mundo.json")
    nomes = {**mundo["nomes"], **{g["iso3"]: g["nome"] for g in mundo["grupos"]}}
    alvo = _norm(texto)
    for k, n in nomes.items():
        if alvo in (_norm(k), _norm(n)):
            return k, n
    achados = [(k, n) for k, n in nomes.items() if alvo in _norm(n)]
    if len(achados) == 1:
        return achados[0]
    dica = ", ".join(n for _, n in achados[:8]) or "use `mundo` sem argumentos"
    raise ErroDeConsulta(f"país ou grupo '{texto}' não encontrado ou ambíguo: {dica}")


def mundo(args: dict[str, Any]) -> Any:
    mundo_ = arquivo("mundo.json")
    metricas = _metricas_mundo()
    id_ = str(args.get("metrica", ""))
    pais = str(args.get("pais", ""))
    ano = args.get("ano")

    if not id_:  # o catálogo
        return {
            "resumo": mundo_.get("resumo", ""),
            "edicao": mundo_["edicao"],
            "ano_corrente": mundo_["ano_corrente"],
            "metricas": [
                {
                    "id": i,
                    "nome": (m["longo"] or m["todos"])["nome"],
                    "unidade": (m["longo"] or m["todos"])["unidade"],
                    "anos": [
                        min((m["longo"] or m["todos"])["anos"]),
                        max((m["todos"] or m["longo"])["anos"]),
                    ],
                    "ultimo_ano_realizado": _ultimo_realizado(m),
                }
                for i, m in metricas.items()
            ],
            "grupos": [g["iso3"] + ": " + g["nome"] for g in mundo_["grupos"]],
            "comparados_de_perto": [p["iso3"] + ": " + p["nome"] for p in mundo_["paises"]],
        }

    if id_ not in metricas:
        raise ErroDeConsulta(f"métrica desconhecida: {id_}. As que existem: {', '.join(metricas)}")
    m = metricas[id_]
    base = m["longo"] or m["todos"]
    cabecalho = {
        "id": id_,
        "nome": base["nome"],
        "descricao": base.get("descricao", ""),
        "unidade": base["unidade"],
        "maior_e_melhor": base.get("maior_e_melhor"),
        "fonte": base["fonte"],
    }

    if pais:  # a série de um país ou grupo, a mais longa que há
        sigla, nome = _entidade(pais)
        fonte = next((x for x in (m["longo"], m["todos"]) if x and sigla in x["valores"]), None)
        if fonte is None:
            raise ErroDeConsulta(f"{nome} não tem {id_} na fonte.")
        corrido = fonte.get("primeiro_ano_projetado")
        return {
            **cabecalho,
            "pais": sigla,
            "nome_do_pais": nome,
            "projecao_a_partir_de": corrido,
            "pontos": [
                [a, _numero(v)]
                for a, v in zip(fonte["anos"], fonte["valores"][sigla], strict=True)
                if v is not None
            ],
        }

    # o ranking de um ano: o arquivo dos países (todos, de 2020 em diante); antes disso, só os
    # 22 comparados de perto, na série longa
    longo = m["longo"]
    fonte = m["todos"] or longo
    if ano is None:
        ano = _ultimo_realizado(m) or max(fonte["anos"])
    if int(ano) not in fonte["anos"] and longo and int(ano) in longo["anos"]:
        fonte = longo
    if int(ano) not in fonte["anos"]:
        todos_anos = [*fonte["anos"], *(longo["anos"] if longo else [])]
        raise ErroDeConsulta(
            f"ano {ano} fora da série de {id_}: {min(todos_anos)} a {max(todos_anos)}"
        )
    grupos = {g["iso3"] for g in mundo_["grupos"]}
    nomes = {**mundo_["nomes"], **{g["iso3"]: g["nome"] for g in mundo_["grupos"]}}

    def do_ano(f: dict[str, Any]) -> dict[str, float]:
        k = f["anos"].index(int(ano))
        return {s: v[k] for s, v in f["valores"].items() if v[k] is not None}

    paises = {s: v for s, v in do_ano(fonte).items() if s not in grupos}
    linhas = sorted(paises.items(), key=lambda x: -x[1])
    grupos_ano = {s: v for s, v in do_ano(longo).items() if s in grupos} if longo else {}
    if int(ano) not in (longo or {"anos": []})["anos"]:
        grupos_ano = {}
    proj = (longo or fonte).get("primeiro_ano_projetado")
    return {
        **cabecalho,
        "ano": int(ano),
        "projecao": bool(proj and int(ano) >= proj),
        "brasil": next(
            (
                {"posicao": i + 1, "de": len(linhas), "valor": _numero(v)}
                for i, (s, v) in enumerate(linhas)
                if s == "BRA"
            ),
            None,
        ),
        "grupos": {nomes[s]: _numero(v) for s, v in grupos_ano.items()},
        "ranking": [{"pais": nomes.get(s, s), "iso3": s, "valor": _numero(v)} for s, v in linhas],
    }


def _ultimo_realizado(m: dict[str, Any]) -> int | None:
    """O último ano que a fonte não chama de projeção (o da métrica sem projeção, o último)."""
    fonte = m["longo"] or m["todos"]
    proj = fonte.get("primeiro_ano_projetado")
    anos = [a for a in fonte["anos"] if proj is None or a < proj]
    return max(anos) if anos else None


FERRAMENTAS: dict[str, tuple[str, dict[str, Any], Callable[[dict[str, Any]], Any]]] = {
    "painel": (
        "Visão geral do painel da economia brasileira: os assuntos (com a manchete e as partes "
        "de cada um), e quais fontes estão fora do ar. Comece por aqui.",
        {},
        painel,
    ),
    "buscar": (
        "Procura número, gráfico ou tabela por nome ou sinônimo ('desemprego', "
        "'carestia', 'dívida pública'). Devolve título, onde mora e o endereço.",
        {"consulta": {"type": "string"}, "limite": {"type": "integer", "default": 15}},
        buscar,
    ),
    "assunto": (
        "Um assunto inteiro: os números de hoje (valor, unidade, data, fonte), e os ids dos "
        "gráficos e tabelas para pedir com `serie` e `tabela`. Ids: atividade, trabalho, "
        "inflacao, juros, externo, fiscal, impostos, longo-prazo, riscos, laboratorio, previsoes, "
        "resumo (o que saiu por último contra o Focus). Estados, estatais e Brasil no mundo têm "
        "ferramentas próprias; os indicadores de alerta, a `alertas`.",
        {"id": {"type": "string"}},
        assunto,
    ),
    "serie": (
        "Os pontos de um gráfico de série no tempo, com unidade, fonte e data. Por padrão os "
        "últimos 24 pontos; `desde`/`ate` (aaaa-mm-dd) e `ultimos` mudam o recorte; `series` "
        "filtra por nome.",
        {
            "id": {"type": "string"},
            "assunto": {"type": "string", "description": "desempata ids repetidos"},
            "desde": {"type": "string"},
            "ate": {"type": "string"},
            "ultimos": {"type": "integer"},
            "series": {"type": "array", "items": {"type": "string"}},
        },
        serie,
    ),
    "tabela": (
        "Uma tabela do painel (colunas, linhas com unidade, fonte e nota).",
        {"id": {"type": "string"}, "assunto": {"type": "string"}},
        tabela,
    ),
    "estados": (
        "Os 27 estados. Sem argumentos: o catálogo de métricas (PIB, desocupação, crédito, "
        "contas do governo do estado...) e seus períodos. Com `metrica`: o ranking das UFs "
        "(`periodo` escolhe outro; `capitais`=true para as métricas das capitais). Com `metrica` "
        "e `uf`: a série daquela UF. Só com `uf`: o valor mais novo de cada métrica.",
        {
            "metrica": {"type": "string"},
            "uf": {"type": "string", "description": "sigla: SP, RJ..."},
            "periodo": {"type": "string", "description": "como no catálogo: '2º tri/2026'"},
            "capitais": {"type": "boolean"},
        },
        estados,
    ),
    "estado_contas": (
        "As contas do governo de um estado (Siconfi): de onde vem a receita, em que gasta, a "
        "dívida, o PIB por setor, a série anual e números como investimento e dívida com a "
        "União. `bloco` pede um só: receita, despesa_grupo, despesa_funcao, divida, deducoes, "
        "pib_setor, numeros, historico ou piramide (pirâmide etária).",
        {"uf": {"type": "string"}, "bloco": {"type": "string"}},
        estado_contas,
    ),
    "estatais": (
        "Estatais, uma a uma. `esfera` 'federal' (44, Sest) ou 'estadual' (298, Tesouro). Sem "
        "`id`: a lista, com lucro ou prejuízo mais recente (`busca` filtra por nome, setor ou "
        "UF; `limite`). Com `id`: a ficha, com destaques e o ano a ano (receita, lucro, "
        "dividendos, saldo com o dono, pessoal). O caixa agregado da União está em `assunto` "
        "fiscal.",
        {
            "esfera": {"type": "string", "enum": ["federal", "estadual"], "default": "federal"},
            "id": {"type": "string"},
            "busca": {"type": "string"},
            "limite": {"type": "integer", "default": 60},
        },
        estatais,
    ),
    "mundo": (
        "Brasil no mundo (FMI, Penn World Table): 27 métricas (PIB, inflação, juro, dívida, "
        "produtividade...). Sem argumentos: o catálogo, os grupos e os países de perto. Com "
        "`metrica`: o ranking de todos os países num `ano` (o último realizado, se vazio), com "
        "a posição do Brasil e os grupos (Mundo, G7, emergentes). Com `metrica` e `pais` "
        "(nome ou iso3 ou grupo): a série, com a projeção marcada.",
        {
            "metrica": {"type": "string"},
            "pais": {"type": "string"},
            "ano": {"type": "integer"},
        },
        mundo,
    ),
    "glossario": (
        "Definição de sigla ou termo técnico (Selic, IPCA, NTN-B, resultado primário...).",
        {"termo": {"type": "string"}},
        glossario,
    ),
    "alertas": (
        "O painel de alerta de Riscos: cada indicador contra a própria história, o que é, "
        "por que é alerta e a que pode levar. Não há nota única de risco.",
        {},
        alertas,
    ),
}

OBRIGATORIOS = {
    "buscar": ["consulta"],
    "assunto": ["id"],
    "serie": ["id"],
    "tabela": ["id"],
    "glossario": ["termo"],
    "estado_contas": ["uf"],
}


def _esquema(nome: str, props: dict[str, Any]) -> dict[str, Any]:
    return {"type": "object", "properties": props, "required": OBRIGATORIOS.get(nome, [])}


def chamar(nome: str, args: dict[str, Any]) -> dict[str, Any]:
    """Executa uma ferramenta; erro de consulta volta como resultado `isError`, não exceção."""
    try:
        if nome not in FERRAMENTAS:
            raise ErroDeConsulta(f"ferramenta desconhecida: {nome}")
        resultado = FERRAMENTAS[nome][2](args)
        texto = json.dumps(resultado, ensure_ascii=False, separators=(",", ":"))
        if len(texto) > MAX_TEXTO:
            texto = texto[:MAX_TEXTO] + "…[cortado: peça um recorte menor (`desde`, `ultimos`)]"
        return {"content": [{"type": "text", "text": texto}]}
    except ErroDeConsulta as erro:
        return {"content": [{"type": "text", "text": str(erro)}], "isError": True}


# ------------------------------------------------------------------ JSON-RPC


def responder(msg: dict[str, Any]) -> dict[str, Any] | None:
    metodo, id_ = msg.get("method"), msg.get("id")
    if id_ is None:  # notificação (initialized, cancelled...): sem resposta
        return None
    if metodo == "initialize":
        resultado: Any = {
            "protocolVersion": VERSAO_PROTOCOLO,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "sacibras", "version": "0.1.0"},
            "instructions": (
                "Painel da economia brasileira (BC, IBGE, Tesouro, FMI...). Só leitura. Cite a "
                "fonte e a data de referência que cada resposta traz. Comece por `painel` ou "
                "`buscar`."
            ),
        }
    elif metodo == "ping":
        resultado = {}
    elif metodo == "tools/list":
        resultado = {
            "tools": [
                {"name": n, "description": d, "inputSchema": _esquema(n, p)}
                for n, (d, p, _) in FERRAMENTAS.items()
            ]
        }
    elif metodo == "tools/call":
        params = msg.get("params") or {}
        resultado = chamar(str(params.get("name", "")), params.get("arguments") or {})
    else:
        return {
            "jsonrpc": "2.0",
            "id": id_,
            "error": {"code": -32601, "message": f"método desconhecido: {metodo}"},
        }
    return {"jsonrpc": "2.0", "id": id_, "result": resultado}


def servir() -> int:
    for linha in sys.stdin:
        if not linha.strip():
            continue
        try:
            msg = json.loads(linha)
            resposta = responder(msg) if isinstance(msg, dict) else None
        except ValueError:
            resposta = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": "JSON inválido"},
            }
        if resposta is not None:
            sys.stdout.write(json.dumps(resposta, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0
