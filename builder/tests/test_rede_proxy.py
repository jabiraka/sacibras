"""O site do governo que derruba o runner do GitHub responde pelo Worker da Cloudflare."""

from __future__ import annotations

import httpx
import pytest

from sacibras import rede

PROXY = "https://proxy.exemplo/"


@pytest.fixture
def chamadas(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    feitas: list[str] = []

    def responder(pedido: httpx.Request) -> httpx.Response:
        feitas.append(pedido.url.host)
        if pedido.url.host == "oidc.exemplo":
            assert pedido.url.params["audience"] == "fa-fonte-proxy"
            return httpx.Response(200, json={"value": "token-da-execucao"})
        if pedido.url.host == "proxy.exemplo":
            assert pedido.headers["Authorization"] == "Bearer token-da-execucao"
            assert pedido.url.params["url"] == "https://www.gov.br/x.csv?a=1"
            return httpx.Response(200, content=b"a;b")
        raise httpx.ConnectError("reset", request=pedido)

    falso = httpx.Client(transport=httpx.MockTransport(responder))
    monkeypatch.setattr(rede, "_cliente", falso)
    monkeypatch.setattr(rede, "SO_PELO_PROXY", set())
    monkeypatch.setattr(rede, "FALHAS", [])
    monkeypatch.setattr(rede.time, "sleep", lambda s: None)
    monkeypatch.setenv("SB_FONTE_PROXY", PROXY)
    monkeypatch.setenv("ACTIONS_ID_TOKEN_REQUEST_URL", "https://oidc.exemplo/?v=1")
    monkeypatch.setenv("ACTIONS_ID_TOKEN_REQUEST_TOKEN", "credencial")
    return feitas


def test_cai_para_o_worker_e_o_host_fica_nele(chamadas: list[str]) -> None:
    for _ in range(2):
        assert rede.baixar("https://www.gov.br/x.csv", params={"a": "1"}, validade=0) == b"a;b"
    assert chamadas.count("www.gov.br") == rede.TENTATIVAS  # só da primeira vez
    assert chamadas.count("proxy.exemplo") == 2
    assert rede.FALHAS == []


def test_o_head_tambem(chamadas: list[str]) -> None:
    assert rede.perguntar("https://www.gov.br/x.csv?a=1") == 200


def test_fora_do_actions_a_falha_segue(
    chamadas: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("ACTIONS_ID_TOKEN_REQUEST_URL")
    with pytest.raises(rede.FonteForaDoArError):
        rede.baixar("https://www.gov.br/x.csv", validade=0)
    assert "proxy.exemplo" not in chamadas
    assert rede.FALHAS == ["https://www.gov.br/x.csv"]
