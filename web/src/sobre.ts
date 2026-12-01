// A página "Sobre" (#sobre) e o compartilhar das perguntas (Caio, 01/12/2026: "deixe super
// simples, falando sobre mim e que o projeto é uma iniciativa para trazer mais transparência
// ao debate público").

import { el } from "./pecas";

declare const __ENDERECO__: string;

const REPOSITORIO = "https://github.com/jabiraka/sacibras";

function bloco(titulo: string, ...texto: (string | Node)[]): HTMLElement {
  const caixa = el("section", "vidro conclusao");
  const p = el("p", "conclusao-texto");
  p.append(...texto);
  caixa.append(el("h3", "conclusao-titulo", titulo), p);
  return caixa;
}

function elo(texto: string, href: string): HTMLAnchorElement {
  const a = el("a", "", texto);
  a.href = href;
  a.target = "_blank";
  a.rel = "noopener";
  return a;
}

export function vistaSobre(conteudo: HTMLElement): void {
  const secao = el("section", "secao sobre");
  const topo = el("header", "secao-topo");
  topo.append(el("h2", "", "Sobre o sacibras"));
  const corpo = el("div", "secao-corpo");
  corpo.append(
    el(
      "p",
      "secao-resumo",
      "O sacibras é uma iniciativa para trazer mais transparência ao debate público: as " +
        "perguntas que mais se discutem sobre a economia brasileira, respondidas com o dado " +
        "oficial, a fonte e a data.",
    ),
    bloco("Quem faz", "Feito por Caio, por conta própria, sem patrocínio nem partido."),
    bloco(
      "Como funciona",
      "Um programa de ",
      elo("código aberto", REPOSITORIO),
      " lê o IBGE, o Banco Central, o Tesouro e outras fontes oficiais todo dia útil. Onde o " +
        "cálculo é nosso, a tela diz. Nada aqui é recomendação de investimento.",
    ),
    bloco(
      "Achou um erro?",
      "Avise no ",
      elo("X (@LadislauCaio)", "https://x.com/LadislauCaio"),
      " ou no ",
      elo("GitHub", `${REPOSITORIO}/issues`),
      ". As visitas são contadas sem cookie e sem saber quem você é.",
    ),
  );
  secao.append(topo, corpo);
  conteudo.replaceChildren(secao);
}

/** "Compartilhar" e "Postar no X" de uma pergunta, com o endereço da página estática dela
 *  (scripts/paginas.mjs), que traz o cartão com a pergunta. */
export function compartilhar(id: string, titulo: string): HTMLElement {
  const url = `https://${__ENDERECO__}/pergunta/${id}/`;
  const linha = el("div", "compartilhar");
  const botao = el("button", "pilula", "Compartilhar");
  botao.type = "button";
  botao.addEventListener("click", () => {
    if (navigator.share) {
      void navigator.share({ title: titulo, url }).catch(() => undefined);
      return;
    }
    void navigator.clipboard.writeText(url).then(
      () => {
        botao.textContent = "Link copiado";
        window.setTimeout(() => (botao.textContent = "Compartilhar"), 2000);
      },
      () => window.prompt("Copie o link:", url),
    );
  });
  const x = el("a", "pilula", "Postar no X");
  x.href = `https://x.com/intent/post?text=${encodeURIComponent(titulo)}&url=${encodeURIComponent(url)}`;
  x.target = "_blank";
  x.rel = "noopener";
  linha.append(botao, x);
  return linha;
}
