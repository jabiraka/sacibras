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
        "perguntas": [
            {"id": q["id"], "titulo": q["titulo"], "tema": q.get("tema", "")}
            for q in p.get("perguntas", [])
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


def assunto(args: dict[str, Any]) -> Any:
    sec = _secao(str(args.get("id", "")))
    return {
        "id": sec["id"],
        "titulo": sec["titulo"],
        "resumo": sec.get("resumo", ""),
        "partes": sec.get("subcategorias", []),
        "numeros": [_cartao(c) for c in sec.get("cartoes", [])],
        "graficos": [
            {"id": g["id"], "titulo": g["titulo"], "manchete": g.get("manchete", "")}
            for g in _achatar(sec.get("graficos", []))
        ],
        "tabelas": [
            {"id": t["id"], "titulo": t["titulo"]} for t in _achatar(sec.get("tabelas", []))
        ],
        "alertas": sec.get("alertas", []),
        "gerado_em": sec.get("gerado_em", ""),
    }


def serie(args: dict[str, Any]) -> Any:
    g, sid = _achar("graficos", str(args.get("id", "")), str(args.get("assunto", "")))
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


def perguntas(args: dict[str, Any]) -> Any:
    todas = arquivo("perguntas.json")["perguntas"]
    id_ = str(args.get("id", ""))
    if not id_:
        return [{"id": q["id"], "titulo": q["titulo"], "resposta": q["resposta"]} for q in todas]
    for q in todas:
        if q["id"] == id_:
            return {
                "id": q["id"],
                "titulo": q["titulo"],
                "resposta": q["resposta"],
                "numeros": [_cartao(c) for c in q.get("numeros", [])],
                "explicacoes": [
                    {k: b[k] for k in ("titulo", "texto") if k in b} for b in q.get("blocos", [])
                ],
                "conclusao": q.get("conclusao", ""),
            }
    raise ErroDeConsulta(f"pergunta desconhecida: {id_}")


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


FERRAMENTAS: dict[str, tuple[str, dict[str, Any], Callable[[dict[str, Any]], Any]]] = {
    "painel": (
        "Visão geral do painel da economia brasileira: os assuntos (com a manchete e as partes "
        "de cada um), as perguntas e quais fontes estão fora do ar. Comece por aqui.",
        {},
        painel,
    ),
    "buscar": (
        "Procura número, gráfico, tabela ou pergunta por nome ou sinônimo ('desemprego', "
        "'carestia', 'dívida pública'). Devolve título, onde mora e o endereço.",
        {"consulta": {"type": "string"}, "limite": {"type": "integer", "default": 15}},
        buscar,
    ),
    "assunto": (
        "Um assunto inteiro: os números de hoje (valor, unidade, data, fonte), e os ids dos "
        "gráficos e tabelas para pedir com `serie` e `tabela`. Ids: atividade, trabalho, "
        "inflacao, juros, externo, fiscal, impostos, longo-prazo, riscos, laboratorio, previsoes.",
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
    "perguntas": (
        "Sem `id`, lista as perguntas com a resposta curta ('Por que o juro é tão alto?'). Com "
        "`id`, a resposta, os números, as explicações e a conclusão.",
        {"id": {"type": "string"}},
        perguntas,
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
