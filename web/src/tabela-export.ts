// CSV, PNG e Copiar das tabelas, na mesma ordem e com a mesma imagem dos gráficos
// (Caio, 29/11/2026: "coloque a opção de copiar ou CSV, PNG nas tabelas também").
import { botoesDaImagem, tema, type Desenho } from "./grafico";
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

/** A tabela pintada no canvas, para o PNG e o "Copiar". */
function desenhoDaTabela(t: TabelaAberta): Desenho {
  const tm = tema();
  const familia = getComputedStyle(document.body).fontFamily;
  const fonte = (peso: number) => `${peso} 13px ${familia}`;
  const medidor = document.createElement("canvas").getContext("2d");
  const medir = (s: string, peso = 400): number => {
    if (!medidor) return s.length * 7;
    medidor.font = fonte(peso);
    return medidor.measureText(s).width;
  };
  const lin = t.linhas.map((l) => ({ l, c: celulas(l) }));
  const n = t.colunas.length;
  const rot = Math.min(260, Math.max(80, ...lin.map(({ l }) => medir(rotuloDaLinha(l), 600) + 16)));
  const larg = t.colunas.map((c, i) =>
    Math.min(220, Math.max(60, medir(c, 600) + 20, ...lin.map(({ c: cs }) => medir(cs[i] ?? "") + 20))),
  );
  const w = Math.round(rot + larg.reduce((a, b) => a + b, 0));
  const alt = 26;
  const grupos = new Set(t.linhas.map((l) => l.grupo).filter(Boolean)).size;
  const h = alt * (1 + t.linhas.length + grupos);
  return {
    w,
    h,
    pintar: (ctx, x0, y0) => {
      ctx.textBaseline = "middle";
      let y = y0;
      ctx.font = fonte(600);
      ctx.fillStyle = tm.tinta2;
      ctx.textAlign = "right";
      let x = x0 + rot;
      for (let i = 0; i < n; i++) {
        x += larg[i] ?? 0;
        ctx.fillText(t.colunas[i] ?? "", x - 10, y + alt / 2);
      }
      y += alt;
      ctx.strokeStyle = tm.fio;
      ctx.lineWidth = 1;
      let grupo = "";
      for (const { l, c } of lin) {
        if (l.grupo && l.grupo !== grupo) {
          ctx.textAlign = "left";
          ctx.font = fonte(600);
          ctx.fillStyle = tm.tinta;
          ctx.fillText(l.grupo, x0 + 4, y + alt / 2);
          y += alt;
        }
        grupo = l.grupo ?? "";
        ctx.beginPath();
        ctx.moveTo(x0, y + 0.5);
        ctx.lineTo(x0 + w, y + 0.5);
        ctx.stroke();
        ctx.textAlign = "left";
        ctx.font = fonte(600);
        ctx.fillStyle = tm.tinta;
        ctx.fillText(rotuloDaLinha(l), x0 + 4, y + alt / 2, rot - 8);
        ctx.font = fonte(400);
        ctx.textAlign = "right";
        let xc = x0 + rot;
        for (let i = 0; i < n; i++) {
          xc += larg[i] ?? 0;
          ctx.fillText(c[i] ?? "", xc - 10, y + alt / 2, (larg[i] ?? 60) - 14);
        }
        y += alt;
      }
      ctx.textAlign = "left";
    },
  };
}

/** Os botões CSV, PNG e Copiar, para o rodapé da tabela; `atual` diz o que está na tela
 *  (a visão escolhida na lista). */
export function botoesDaTabela(atual: () => TabelaAberta): HTMLElement {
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
      nota: t.nota || undefined,
      legenda: [],
      desenho: desenhoDaTabela(t),
    };
  });
  for (const b of imagem) {
    b.title = b.title.replace("do gráfico", "da tabela");
  }
  acoes.append(csv, ...imagem);
  return acoes;
}
