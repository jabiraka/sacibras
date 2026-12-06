// "Mapa": a tabela de uma linha por estado pintada no mapa (Caio, 06/12/2026: "outras formas
// de visualizar o mesmo dado da tabela"). A lista "Coluna" escolhe o que pinta; a escala é a
// do mapa de Estados (um tom, do claro ao verde fundo) e, se a coluna tem negativo, vai do
// vermelho ao verde passando pelo papel. Ao lado, os três maiores, os três menores e o Brasil.
// A malha é a mesma de Estados (src/mapa/ufs.json).
import * as Plot from "@observablehq/plot";
import type { Feature, FeatureCollection, Geometry } from "geojson";
import { feature } from "topojson-client";
import type { GeometryCollection, Topology } from "topojson-specification";
import { numero } from "./formato";
import { tema, type Desenho } from "./grafico";
import malha from "./mapa/ufs.json";
import { el } from "./pecas";
import { listaSuspensa } from "./pontos";
import { eMedidor, LARGURA, type TabelaAberta } from "./tabela-export";
import { registrarVista, soNumeros } from "./tabela-vistas";
import "./tabela-mapa.css";

type PropriedadesUF = { uf: string; area: number };
type UFNoMapa = Feature<Geometry, PropriedadesUF>;

const topologia = malha as unknown as Topology<{ ufs: GeometryCollection<PropriedadesUF> }>;
const UFS = feature(topologia, topologia.objects.ufs) as FeatureCollection<Geometry, PropriedadesUF>;

const NOMES: Record<string, string> = {
  AC: "Acre",
  AL: "Alagoas",
  AP: "Amapá",
  AM: "Amazonas",
  BA: "Bahia",
  CE: "Ceará",
  DF: "Distrito Federal",
  ES: "Espírito Santo",
  GO: "Goiás",
  MA: "Maranhão",
  MT: "Mato Grosso",
  MS: "Mato Grosso do Sul",
  MG: "Minas Gerais",
  PA: "Pará",
  PB: "Paraíba",
  PR: "Paraná",
  PE: "Pernambuco",
  PI: "Piauí",
  RJ: "Rio de Janeiro",
  RN: "Rio Grande do Norte",
  RS: "Rio Grande do Sul",
  RO: "Rondônia",
  RR: "Roraima",
  SC: "Santa Catarina",
  SP: "São Paulo",
  SE: "Sergipe",
  TO: "Tocantins",
};

/** Sem acento, sem caixa, sem o que vem entre parênteses ("São Paulo (11)"). */
function normal(s: string): string {
  return s
    .replace(/\(.*?\)/g, " ")
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase()
    .replace(/[^a-z ]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

const POR_NOME = new Map<string, string>(Object.entries(NOMES).map(([uf, nome]) => [normal(nome), uf]));
const BRASIL = new Set(["brasil", "total", "pais", "brasil total", "total do pais"]);

/** A sigla da linha ("SP", "São Paulo", "sao paulo (11)"), "BR" para o Brasil, ou nada. */
function siglaDe(rotulo: string): string | null {
  const r = rotulo.trim().replace(/\s*\(.*?\)\s*$/, "");
  if (/^[A-Z]{2}$/.test(r) && NOMES[r]) return r;
  const n = normal(rotulo);
  if (BRASIL.has(n)) return "BR";
  return POR_NOME.get(n) ?? null;
}

interface Leitura {
  /** Por sigla: o índice da linha. */
  linhas: Map<string, number>;
  brasil: number | null;
}

function ler(t: TabelaAberta): Leitura {
  const linhas = new Map<string, number>();
  let brasil: number | null = null;
  t.linhas.forEach((l, i) => {
    const s = siglaDe(l.rotulo);
    if (s === "BR") brasil ??= i;
    else if (s && !linhas.has(s)) linhas.set(s, i);
  });
  return { linhas, brasil };
}

function podeMapa(t: TabelaAberta): boolean {
  if (!t.colunas.length || !soNumeros(t)) return false;
  const { linhas } = ler(t);
  if (linhas.size < 20) return false;
  // Só os estados e o Brasil: tabela com outras linhas não é por estado.
  if (t.linhas.length > linhas.size + 1) return false;
  return t.colunas.some((_, c) => [...linhas.values()].some((i) => t.linhas[i]?.valores[c] != null));
}

// ------------------------------------------------------------------ a escala

/** Uma cor entre as duas pontas (hex), com `f` de 0 a 1 (a mesma conta de Estados). */
function misturar(de: string, ate: string, f: number): string {
  const canal = (hex: string, i: number): number => parseInt(hex.slice(1 + 2 * i, 3 + 2 * i), 16);
  const partes = [0, 1, 2].map((i) =>
    Math.round(canal(de, i) + (canal(ate, i) - canal(de, i)) * f)
      .toString(16)
      .padStart(2, "0"),
  );
  return `#${partes.join("")}`;
}

interface Escala {
  min: number;
  max: number;
  divergente: boolean;
  cor: (v: number | null) => string;
  /** Quão escura é a cor (0 a 1): o rótulo vira claro acima de 0,55. */
  forca: (v: number) => number;
  /** As cores da régua, da esquerda para a direita, com a posição (0 a 1). */
  paradas: [string, number][];
  /** Onde fica o zero na régua (só na divergente). */
  zero?: number;
}

function cssVar(nome: string): string {
  return getComputedStyle(document.documentElement).getPropertyValue(nome).trim();
}

function escala(valores: number[]): Escala {
  const claro = cssVar("--mapa-claro");
  const escuro = cssVar("--mapa-escuro");
  const semDado = cssVar("--mapa-sem-dado");
  const papel = cssVar("--superficie");
  const negativo = cssVar("--vermelho");
  const min = Math.min(...valores);
  const max = Math.max(...valores);
  if (min < 0 && max > 0) {
    const teto = Math.max(-min, max) || 1;
    const forca = (v: number): number => Math.abs(v) / teto;
    return {
      min,
      max,
      divergente: true,
      forca,
      cor: (v) =>
        v === null ? semDado : v < 0 ? misturar(papel, negativo, forca(v)) : misturar(papel, escuro, forca(v)),
      paradas: [
        [misturar(papel, negativo, -min / teto), 0],
        [papel, -min / (max - min)],
        [misturar(papel, escuro, max / teto), 1],
      ],
      zero: -min / (max - min),
    };
  }
  // Tudo de um lado só: do claro ao escuro, o escuro na ponta mais longe do zero.
  const invertido = max <= 0;
  const forca = (v: number): number => {
    const f = (v - min) / (max - min || 1);
    return invertido ? 1 - f : f;
  };
  return {
    min,
    max,
    divergente: false,
    forca,
    cor: (v) => (v === null ? semDado : misturar(claro, escuro, forca(v))),
    paradas: [
      [invertido ? escuro : claro, 0],
      [invertido ? claro : escuro, 1],
    ],
  };
}

// ------------------------------------------------------------------ a coluna aberta

interface Coluna {
  indice: number;
  nome: string;
  casas: number;
  /** Por sigla. */
  valor: Map<string, number | null>;
  brasil: number | null;
  escala: Escala;
  maiores: [string, number][];
  menores: [string, number][];
}

function coluna(t: TabelaAberta, leitura: Leitura, c: number): Coluna {
  const valor = new Map<string, number | null>();
  let casas = 0;
  for (const [uf, i] of leitura.linhas) {
    const l = t.linhas[i];
    valor.set(uf, l?.valores[c] ?? null);
    casas = Math.max(casas, l?.casas ?? 0);
  }
  const lista = [...valor].filter((x): x is [string, number] => x[1] !== null).sort((a, b) => b[1] - a[1]);
  const b = leitura.brasil === null ? null : (t.linhas[leitura.brasil]?.valores[c] ?? null);
  return {
    indice: c,
    nome: t.colunas[c] ?? "",
    casas,
    valor,
    brasil: b,
    escala: escala(lista.length ? lista.map((x) => x[1]) : [0]),
    maiores: lista.slice(0, 3),
    menores: lista.slice(-3).reverse(),
  };
}

const escrito = (col: Coluna, v: number | null): string => (v === null ? "sem dado" : numero(v, col.casas));

/** O mapa em SVG (Plot), na largura dada. `rotulos`: a sigla nos estados grandes. */
function svgDoMapa(col: Coluna, largura: number, rotulos: boolean, dica: boolean): SVGSVGElement {
  const estreito = largura < 400;
  const valorDe = (d: UFNoMapa): number | null => col.valor.get(d.properties.uf) ?? null;
  const comRotulo = rotulos
    ? UFS.features.filter((d) => d.properties.area > (estreito ? 70000 : 50000) && d.properties.uf !== "PE")
    : [];
  const marcas: Plot.Markish[] = [
    Plot.geo(UFS.features, {
      fill: (d: UFNoMapa) => col.escala.cor(valorDe(d)),
      // Na escala que passa pelo papel, o estado perto de zero some no fundo: contorno em tinta.
      stroke: cssVar(col.escala.divergente ? "--eixo" : "--superficie"),
      strokeWidth: col.escala.divergente ? 0.6 : 0.9,
    }),
    Plot.text(
      comRotulo,
      Plot.centroid({
        text: (d: UFNoMapa) => d.properties.uf,
        fill: (d: UFNoMapa) => {
          const v = valorDe(d);
          return v !== null && col.escala.forca(v) > 0.55 ? cssVar("--mapa-texto-alto") || "#fff" : cssVar("--tinta");
        },
        fontSize: estreito ? 9.5 : 11,
        fontWeight: 600,
      }),
    ),
  ];
  if (dica) {
    marcas.push(
      Plot.tip(
        UFS.features,
        Plot.pointer(
          Plot.centroid({
            title: (d: UFNoMapa) => `${NOMES[d.properties.uf] ?? d.properties.uf}\n${col.nome}: ${escrito(col, valorDe(d))}`,
            fontSize: 12,
          }),
        ),
      ),
    );
  }
  const svg = Plot.plot({
    width: largura,
    height: Math.round(largura * 0.98),
    margin: 4,
    projection: { type: "mercator", domain: UFS },
    style: { background: "transparent", fontFamily: "inherit", overflow: "visible" },
    marks: marcas,
  }) as SVGSVGElement;
  return svg;
}

// ------------------------------------------------------------------ na tela

function regua(col: Coluna): HTMLElement {
  const caixa = el("div", "tmapa-escala");
  const barra = el("i");
  barra.style.background = `linear-gradient(90deg, ${col.escala.paradas.map(([c, p]) => `${c} ${(p * 100).toFixed(1)}%`).join(", ")})`;
  if (col.escala.zero !== undefined) {
    // O zero marcado na régua: vermelho abaixo, verde acima.
    const zero = el("b");
    zero.style.left = `${(col.escala.zero * 100).toFixed(1)}%`;
    barra.append(zero);
    caixa.classList.add("com-zero");
  }
  caixa.append(el("span", "", numero(col.escala.min, col.casas)), barra, el("span", "", numero(col.escala.max, col.casas)));
  return caixa;
}

function lado(col: Coluna): HTMLElement {
  const caixa = el("div", "tmapa-lado");
  const bloco = (titulo: string, itens: [string, number][]): void => {
    if (!itens.length) return;
    caixa.append(el("p", "tmapa-titulo", titulo));
    const ol = el("ol", "tmapa-lista");
    for (const [uf, v] of itens) {
      const li = el("li");
      const ponto = el("i");
      ponto.style.background = col.escala.cor(v);
      li.append(ponto, el("span", "", NOMES[uf] ?? uf), el("strong", "", numero(v, col.casas)));
      ol.append(li);
    }
    caixa.append(ol);
  };
  bloco("Maiores", col.maiores);
  bloco("Menores", col.menores);
  if (col.brasil !== null) {
    const p = el("p", "tmapa-brasil");
    p.append(el("span", "", "Brasil"), el("strong", "", numero(col.brasil, col.casas)));
    caixa.append(p);
  }
  return caixa;
}

function montarMapa(t: TabelaAberta): { no: HTMLElement; desenho: () => Desenho; sub: () => string } {
  const leitura = ler(t);
  const comDado = t.colunas
    .map((nome, c) => ({ nome, c }))
    .filter(({ c }) => [...leitura.linhas.values()].some((i) => t.linhas[i]?.valores[c] != null));
  let atual = coluna(t, leitura, comDado[0]?.c ?? 0);

  const raiz = el("div", "tmapa");
  const corpo = el("div", "tmapa-corpo");
  const quadro = el("div", "tmapa-mapa");
  const alvo = el("div", "tmapa-svg");
  quadro.append(alvo);
  let largura = 0;
  const pintarMapa = (): void => {
    if (!largura) return;
    const svg = svgDoMapa(atual, largura, true, true);
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", `${t.titulo}: ${atual.nome}, por estado. A tabela traz todos os valores.`);
    alvo.replaceChildren(svg);
  };
  const pintar = (): void => {
    pintarMapa();
    quadro.replaceChildren(alvo, regua(atual));
    corpo.replaceChildren(quadro, lado(atual));
  };
  new ResizeObserver(() => {
    const w = Math.floor(alvo.clientWidth);
    if (w > 0 && Math.abs(w - largura) > 2) {
      largura = w;
      pintarMapa();
    }
  }).observe(alvo);

  if (comDado.length > 1) {
    const { caixa } = listaSuspensa(
      `tmapa-${t.id}`,
      "Coluna",
      comDado.map(({ nome, c }) => ({ valor: String(c), rotulo: nome })),
      String(atual.indice),
      (valor) => {
        atual = coluna(t, leitura, Number(valor));
        pintar();
      },
    );
    const barra = el("div", "tmapa-controles");
    barra.append(caixa);
    raiz.append(barra);
  }
  pintar();
  raiz.append(corpo);
  return {
    no: raiz,
    desenho: () => desenhoDoMapa(atual),
    sub: () => (t.subtitulo ? `${atual.nome} · ${t.subtitulo}` : atual.nome),
  };
}

// ------------------------------------------------------------------ no canvas

/** O mapa e a lista ao lado, para o PNG: os contornos saem do SVG do Plot (Path2D). */
function desenhoDoMapa(col: Coluna): Desenho {
  const tm = tema();
  const familia = getComputedStyle(document.body).fontFamily;
  const px = 15;
  const fonte = (peso: number, tam = px) => `${peso} ${tam}px ${familia}`;
  const mapaW = 400;
  const svg = svgDoMapa(col, mapaW, true, false);
  const caminhos = [...svg.querySelectorAll('g[aria-label="geo"] path')].map((p) => ({
    d: p.getAttribute("d") ?? "",
    cor: p.getAttribute("fill") ?? col.escala.cor(null),
  }));
  const rotulos = [...svg.querySelectorAll('g[aria-label="text"] text')].map((n) => {
    const num = (a: string): number => Number.parseFloat(n.getAttribute(a) ?? "") || 0;
    // O Plot põe o y em "em" (0.32em): só vale o número em px; o centro vem no translate.
    let x = num("x");
    let y = (n.getAttribute("y") ?? "").endsWith("em") ? 0 : num("y");
    const m = /translate\(([-\d.]+),?\s*([-\d.]+)\)/.exec(n.getAttribute("transform") ?? "");
    if (m) {
      x += Number(m[1]);
      y += Number(m[2]);
    }
    return { x, y, texto: n.textContent ?? "", cor: n.getAttribute("fill") ?? tm.tinta };
  });
  const mapaH = Math.round(mapaW * 0.98);
  const ladoX = mapaW + 28;
  const ladoW = LARGURA - ladoX;
  const linhaAlt = Math.round(px * 1.7);
  const medidor = eMedidor();
  const corta = (s: string, w: number, peso: number): string => {
    if (!medidor) return s;
    medidor.font = fonte(peso);
    let r = s;
    while (r.length > 3 && medidor.measureText(r).width > w) r = r.slice(0, -2);
    return r === s ? s : `${r.trimEnd()}…`;
  };
  const itens: ({ titulo: string } | { uf: string; nome: string; v: number })[] = [];
  if (col.maiores.length) itens.push({ titulo: "Maiores" }, ...col.maiores.map(([uf, v]) => ({ uf, nome: NOMES[uf] ?? uf, v })));
  if (col.menores.length) itens.push({ titulo: "Menores" }, ...col.menores.map(([uf, v]) => ({ uf, nome: NOMES[uf] ?? uf, v })));
  if (col.brasil !== null) itens.push({ titulo: "" }, { uf: "BR", nome: "Brasil", v: col.brasil });
  const ladoH = itens.length * linhaAlt;
  const reguaAlt = 34;
  const h = Math.max(mapaH, ladoH + reguaAlt + 10);
  return {
    w: LARGURA,
    h,
    pintar: (ctx, x0, y0) => {
      ctx.save();
      ctx.translate(x0, y0);
      ctx.lineWidth = col.escala.divergente ? 0.6 : 0.9;
      ctx.strokeStyle = col.escala.divergente ? tm.eixo : tm.superficie;
      for (const c of caminhos) {
        const p = new Path2D(c.d);
        ctx.fillStyle = c.cor;
        ctx.fill(p);
        ctx.stroke(p);
      }
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.font = fonte(600, 11);
      for (const r of rotulos) {
        ctx.fillStyle = r.cor;
        ctx.fillText(r.texto, r.x, r.y);
      }
      ctx.restore();

      // A lista ao lado.
      let y = y0;
      ctx.textBaseline = "middle";
      for (const it of itens) {
        const meio = y + linhaAlt / 2;
        if ("titulo" in it) {
          ctx.textAlign = "left";
          ctx.font = fonte(600, 13);
          ctx.fillStyle = tm.tinta2;
          ctx.fillText(it.titulo, x0 + ladoX, meio + 3);
        } else {
          const valor = numero(it.v, col.casas);
          ctx.fillStyle = it.uf === "BR" ? tm.tinta3 : col.escala.cor(it.v);
          ctx.beginPath();
          ctx.arc(x0 + ladoX + 6, meio, 6, 0, Math.PI * 2);
          ctx.fill();
          ctx.strokeStyle = tm.fio;
          ctx.stroke();
          ctx.textAlign = "right";
          ctx.font = fonte(600);
          ctx.fillStyle = tm.tinta;
          ctx.fillText(valor, x0 + LARGURA, meio);
          const valW = medidor ? (medidor.font = fonte(600), medidor.measureText(valor).width) : valor.length * 9;
          ctx.textAlign = "left";
          ctx.font = fonte(it.uf === "BR" ? 600 : 400);
          ctx.fillText(corta(it.nome, ladoW - 20 - valW - 10, 400), x0 + ladoX + 20, meio);
        }
        y += linhaAlt;
      }

      // A régua, embaixo da lista.
      const ry = y0 + ladoH + 16;
      const rx = x0 + ladoX;
      const grad = ctx.createLinearGradient(rx, 0, rx + ladoW, 0);
      for (const [c, p] of col.escala.paradas) grad.addColorStop(Math.min(1, Math.max(0, p)), c);
      ctx.fillStyle = grad;
      ctx.fillRect(rx, ry, ladoW, 8);
      ctx.strokeStyle = tm.fio;
      ctx.strokeRect(rx + 0.5, ry + 0.5, ladoW - 1, 7);
      ctx.font = fonte(400, 13);
      ctx.fillStyle = tm.tinta2;
      ctx.textBaseline = "top";
      ctx.textAlign = "left";
      ctx.fillText(numero(col.escala.min, col.casas), rx, ry + 12);
      ctx.textAlign = "right";
      ctx.fillText(numero(col.escala.max, col.casas), rx + ladoW, ry + 12);
      const z = col.escala.zero;
      if (z !== undefined && z > 0.12 && z < 0.88) {
        ctx.fillStyle = tm.tinta2;
        ctx.fillRect(rx + ladoW * z - 0.5, ry - 3, 1, 14);
        ctx.textAlign = "center";
        ctx.fillText("0", rx + ladoW * z, ry + 12);
      }
      ctx.textAlign = "left";
      ctx.textBaseline = "alphabetic";
    },
  };
}

registrarVista({
  id: "mapa",
  rotulo: "Mapa",
  pode: podeMapa,
  montar: montarMapa,
});
