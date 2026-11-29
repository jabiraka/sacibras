// CSV, PNG e Copiar das tabelas, na mesma ordem e com a mesma imagem dos gráficos
// (Caio, 29/11/2026: "coloque a opção de copiar ou CSV, PNG nas tabelas também").
import { botoesDaImagem, linhasDoTexto, tema, type Desenho } from "./grafico";
import { fonteComEnderecos } from "./fontes";
import { numero } from "./formato";
import { el } from "./pecas";
import type { LinhaTabela } from "./tipos";

export interface TabelaAberta {
  id: string;
  titulo: string;
  subtitulo: string;
  colunas: string[];
  linhas: LinhaTabela[];
  fonte: string;
  nota: string;
}

function celulas(l: LinhaTabela): string[] {
  if (l.textos?.length) return l.textos;
  return l.valores.map((v) => (v === null ? "–" : numero(v, l.casas)));
}

function rotuloDaLinha(l: LinhaTabela): string {
  return l.unidade ? `${l.rotulo} ${l.unidade}` : l.rotulo;
}

function baixarCsv(t: TabelaAberta): void {
  const aspas = (s: string) => `"${s.replaceAll('"', '""')}"`;
  const linhas = [["", ...t.colunas].map(aspas).join(";")];
  let grupo = "";
  for (const l of t.linhas) {
    if (l.grupo && l.grupo !== grupo) linhas.push(aspas(l.grupo));
    grupo = l.grupo ?? "";
    const valores = l.textos?.length
      ? l.textos.map(aspas)
      : l.valores.map((v) => (v === null ? "" : String(v).replace(".", ",")));
    linhas.push([aspas(rotuloDaLinha(l)), ...valores].join(";"));
  }
  linhas.push("", aspas(fonteComEnderecos(`Fonte: ${t.fonte}`)));
  const blob = new Blob(["﻿" + linhas.join("\r\n")], { type: "text/csv;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${t.id}.csv`;
  a.click();
  URL.revokeObjectURL(a.href);
}

const LARGURA = 694; // a imagem sai a 1200 px: o resto é ampliação (`ampliar` na Figura)

function eMedidor(): CanvasRenderingContext2D | null {
  return document.createElement("canvas").getContext("2d");
}

/** A tabela cabe como barras? Só número, sem negativo, poucas linhas e colunas. */
export function podeBarras(colunas: string[], linhas: LinhaTabela[]): boolean {
  if (!colunas.length || colunas.length > 6 || !linhas.length || linhas.length > 12) return false;
  let algum = false;
  for (const l of linhas) {
    if (l.textos?.length) return false;
    for (const v of l.valores) {
      if (v !== null && v < 0) return false;
      if (v !== null) algum = true;
    }
  }
  return algum;
}

/** Quanto vale o fim da barra de cada linha: o maior valor de todas, se a unidade é a mesma;
 *  senão o maior da própria linha. */
function tetos(linhas: LinhaTabela[]): number[] {
  const mesma = new Set(linhas.map((l) => l.unidade)).size === 1;
  const maximo = (l: LinhaTabela) => Math.max(0, ...l.valores.map((v) => v ?? 0));
  const global = Math.max(0, ...linhas.map(maximo));
  return linhas.map((l) => (mesma ? global : maximo(l)) || 1);
}

/** A tabela como barras na tela: um bloco por linha, uma barra por coluna. */
export function corpoEmBarras(colunas: string[], linhas: LinhaTabela[]): HTMLElement {
  const raiz = el("div", "tabela-barras");
  const teto = tetos(linhas);
  linhas.forEach((l, k) => {
    const bloco = el("div", "barras-linha");
    const rotulo = el("strong", "", l.rotulo);
    if (l.unidade) rotulo.append(el("span", "sub", ` ${l.unidade}`));
    bloco.append(rotulo);
    colunas.forEach((c, i) => {
      const v = l.valores[i] ?? null;
      const item = el("div", "barras-item");
      const trilho = el("span", "barras-trilho");
      const barra = el("i");
      barra.style.width = `${v === null ? 0 : (v / (teto[k] ?? 1)) * 100}%`;
      barra.style.background = `var(--serie-${(i % 6) + 1})`;
      trilho.append(barra);
      item.append(el("span", "barras-nome", c), trilho, el("span", "barras-valor", v === null ? "–" : numero(v, l.casas)));
      bloco.append(item);
    });
    raiz.append(bloco);
  });
  return raiz;
}

/** A tabela pintada no canvas: a letra cresce até encher a largura (até 18 px; a imagem
 *  é ampliada depois), e o rótulo longo quebra em linhas em vez de ser espremido. */
function desenhoDaTabela(t: TabelaAberta): Desenho {
  const tm = tema();
  const familia = getComputedStyle(document.body).fontFamily;
  const fonte = (peso: number, px: number) => `${peso} ${px}px ${familia}`;
  const medidor = eMedidor();
  const medir = (s: string, peso: number, px: number): number => {
    if (!medidor) return s.length * px * 0.55;
    medidor.font = fonte(peso, px);
    return medidor.measureText(s).width;
  };
  const lin = t.linhas.map((l) => ({ l, c: celulas(l), nome: rotuloDaLinha(l) }));
  const n = t.colunas.length;
  const mede = (px: number) => {
    const pad = px * 1.4;
    const rot = Math.min(
      Math.max(...lin.map((x) => medir(x.nome, 600, px)), 40) + pad,
      LARGURA * 0.4,
    );
    const larg = t.colunas.map(
      (c, i) => Math.max(medir(c, 600, px), ...lin.map((x) => medir(x.c[i] ?? "", 400, px))) + pad,
    );
    return { rot, larg, total: rot + larg.reduce((a, b) => a + b, 0) };
  };
  let px = 18;
  let m = mede(px);
  while (m.total > LARGURA && px > 13) {
    px -= 1;
    m = mede(px);
  }
  const w = Math.round(Math.max(m.total, LARGURA));
  const folga = (w - m.total) / Math.max(n, 1);
  const larg = m.larg.map((x) => x + folga);
  const rot = m.rot;
  const linhaAlt = Math.round(px * 1.35);
  const vaoAlt = Math.round(px * 1.0);
  const quebras = lin.map((x) => {
    if (!medidor) return [x.nome];
    medidor.font = fonte(600, px);
    return linhasDoTexto(medidor, x.nome, rot - px * 1.4 + 4).slice(0, 3);
  });
  const cab = Math.round(px * 2);
  const grupos = new Set(t.linhas.map((l) => l.grupo).filter(Boolean)).size;
  const alturas = quebras.map((q) => q.length * linhaAlt + vaoAlt);
  const h = cab + alturas.reduce((a, b) => a + b, 0) + grupos * Math.round(px * 2);
  return {
    w,
    h,
    pintar: (ctx, x0, y0) => {
      ctx.textBaseline = "middle";
      let y = y0;
      ctx.font = fonte(600, px);
      ctx.fillStyle = tm.tinta2;
      ctx.textAlign = "right";
      let x = x0 + rot;
      for (let i = 0; i < n; i++) {
        x += larg[i] ?? 0;
        ctx.fillText(t.colunas[i] ?? "", x - px * 0.7, y + cab / 2);
      }
      y += cab;
      ctx.strokeStyle = tm.fio;
      ctx.lineWidth = 1;
      let grupo = "";
      lin.forEach(({ l, c }, k) => {
        if (l.grupo && l.grupo !== grupo) {
          ctx.textAlign = "left";
          ctx.font = fonte(600, px);
          ctx.fillStyle = tm.tinta;
          ctx.fillText(l.grupo, x0 + 4, y + px);
          y += Math.round(px * 2);
        }
        grupo = l.grupo ?? "";
        const alt = alturas[k] ?? linhaAlt;
        ctx.beginPath();
        ctx.moveTo(x0, y + 0.5);
        ctx.lineTo(x0 + w, y + 0.5);
        ctx.stroke();
        const meio = y + alt / 2;
        ctx.textAlign = "left";
        ctx.font = fonte(600, px);
        ctx.fillStyle = tm.tinta;
        const q = quebras[k] ?? [];
        q.forEach((texto, j) => ctx.fillText(texto, x0 + 4, meio - ((q.length - 1) * linhaAlt) / 2 + j * linhaAlt));
        ctx.font = fonte(400, px);
        ctx.textAlign = "right";
        let xc = x0 + rot;
        for (let i = 0; i < n; i++) {
          xc += larg[i] ?? 0;
          ctx.fillText(c[i] ?? "", xc - px * 0.7, meio);
        }
        y += alt;
      });
      ctx.textAlign = "left";
    },
  };
}

/** A tabela como barras no canvas, igual à da tela. */
function desenhoDasBarras(t: TabelaAberta): Desenho {
  const tm = tema();
  const familia = getComputedStyle(document.body).fontFamily;
  const px = 16;
  const fonte = (peso: number) => `${peso} ${px}px ${familia}`;
  const medidor = eMedidor();
  const medir = (s: string, peso: number): number => {
    if (!medidor) return s.length * px * 0.55;
    medidor.font = fonte(peso);
    return medidor.measureText(s).width;
  };
  const teto = tetos(t.linhas);
  const nomeW = Math.min(190, Math.max(...t.colunas.map((c) => medir(c, 400)), 40) + 12);
  const valores = t.linhas.map((l) => l.valores.map((v) => (v === null ? "–" : numero(v, l.casas))));
  const valW = Math.max(...valores.flat().map((s) => medir(s, 600)), 20) + 10;
  const itemAlt = Math.round(px * 1.8);
  const rotAlt = Math.round(px * 1.45);
  const quebras = t.linhas.map((l) => {
    if (!medidor) return [rotuloDaLinha(l)];
    medidor.font = fonte(600);
    return linhasDoTexto(medidor, rotuloDaLinha(l), LARGURA).slice(0, 3);
  });
  const blocos = t.linhas.map((_, k) => (quebras[k]?.length ?? 1) * rotAlt + t.colunas.length * itemAlt + 14);
  const h = blocos.reduce((a, b) => a + b, 0);
  return {
    w: LARGURA,
    h,
    pintar: (ctx, x0, y0) => {
      ctx.textBaseline = "middle";
      let y = y0;
      t.linhas.forEach((l, k) => {
        ctx.textAlign = "left";
        ctx.font = fonte(600);
        ctx.fillStyle = tm.tinta;
        for (const texto of quebras[k] ?? []) {
          ctx.fillText(texto, x0, y + rotAlt / 2);
          y += rotAlt;
        }
        const x1 = x0 + nomeW;
        const x2 = x0 + LARGURA - valW;
        t.colunas.forEach((c, i) => {
          const meio = y + itemAlt / 2;
          const v = l.valores[i] ?? null;
          ctx.textAlign = "left";
          ctx.font = fonte(400);
          ctx.fillStyle = tm.tinta2;
          ctx.fillText(c, x0, meio, nomeW - 6);
          ctx.fillStyle = tm.fio;
          ctx.fillRect(x1, meio - px * 0.45, x2 - x1, px * 0.9);
          if (v !== null) {
            ctx.fillStyle = tm.series[i % tm.series.length] ?? tm.tinta;
            ctx.fillRect(x1, meio - px * 0.45, ((x2 - x1) * v) / (teto[k] ?? 1), px * 0.9);
          }
          ctx.fillStyle = tm.tinta;
          ctx.font = fonte(600);
          ctx.textAlign = "right";
          ctx.fillText(valores[k]?.[i] ?? "", x0 + LARGURA, meio);
          y += itemAlt;
        });
        y += 14;
      });
      ctx.textAlign = "left";
    },
  };
}

/** Os botões da tabela, na ordem dos gráficos: Tabela/Barras, CSV, PNG e Copiar. `atual` diz
 *  o que está na tela (a visão escolhida na lista e se é tabela ou barras). */
export function botoesDaTabela(
  atual: () => TabelaAberta & { barras: boolean },
  alternar: HTMLButtonElement | null,
): HTMLElement {
  const acoes = el("span", "acoes");
  const csv = el("button", "", "CSV");
  csv.type = "button";
  csv.addEventListener("click", () => baixarCsv(atual()));
  const imagem = botoesDaImagem(() => {
    const t = atual();
    return {
      id: t.id,
      titulo: t.titulo,
      sub: t.subtitulo,
      fonte: fonteComEnderecos(`Fonte: ${t.fonte}`),
      // Na imagem só a nota curta: a longa fica na tela.
      nota: t.nota && t.nota.length <= 110 ? t.nota : undefined,
      legenda: [],
      desenho: t.barras ? desenhoDasBarras(t) : desenhoDaTabela(t),
      ampliar: true,
    };
  });
  for (const b of imagem) b.title = b.title.replace("do gráfico", "da tabela");
  if (alternar) acoes.append(alternar);
  acoes.append(csv, ...imagem);
  return acoes;
}
