// Cartão em PNG da pergunta (título, resposta direta, números-chave e pontos principais),
// pronto para copiar e colar num post (X, WhatsApp, LinkedIn) mantendo o padrão visual do site.

import { comUnidade, periodo } from "./formato";
import { linhasDoTexto, tema } from "./grafico";
import { colar, el } from "./pecas";
import type { Cartao, Pergunta } from "./tipos";

declare const __ENDERECO__: string;

const LARGURA = 900;
const MARGEM = 44;

function valorCartao(c: Cartao): string {
  if (c.texto) return c.texto;
  return colar(comUnidade(c.valor, c.unidade, c.casas));
}

/** Gera o PNG (1800 px de largura em 2x) com a pergunta, a resposta, os cartões e o roteiro. */
async function pngDaPergunta(q: Pergunta, temaNome = ""): Promise<Blob | null> {
  const t = tema();
  const css = getComputedStyle(document.documentElement);
  const v = (nome: string, reserva: string) => css.getPropertyValue(nome).trim() || reserva;
  const fundo = v("--superficie", "#fdfcf7");
  const cartaoFundo = v("--vidro-sutil", "rgb(255 255 255 / 45%)");
  const borda = v("--borda", "rgb(20 38 28 / 12%)");
  const familia = getComputedStyle(document.body).fontFamily;
  const fonte = (peso: number, px: number) => `${peso} ${px}px ${familia}`;

  const medidor = document.createElement("canvas").getContext("2d");
  if (!medidor) return null;

  const util = LARGURA - 2 * MARGEM;
  const sobre = temaNome ? `PERGUNTAS · ${temaNome.toUpperCase()}` : "PERGUNTAS";

  const pxTitulo = q.titulo.length > 52 ? 30 : 34;
  const altTitulo = Math.round(pxTitulo * 1.18);
  medidor.font = fonte(600, pxTitulo);
  const linhasTitulo = linhasDoTexto(medidor, colar(q.titulo), util);

  medidor.font = fonte(400, 17);
  const linhasResposta = linhasDoTexto(medidor, colar(q.resposta), util);

  // Até 3 cartões de números-chave lado a lado.
  const cartoes = q.numeros.slice(0, 3);
  const gapCartao = 14;
  const largCartao = cartoes.length ? (util - gapCartao * (cartoes.length - 1)) / cartoes.length : 0;
  const padCartao = 16;
  const utilCartao = Math.max(80, largCartao - 2 * padCartao);

  const medidosCartoes = cartoes.map((c) => {
    medidor.font = fonte(500, 12.5);
    const rotulo = linhasDoTexto(medidor, colar(c.rotulo), utilCartao).slice(0, 2);
    const valor = valorCartao(c);
    medidor.font = fonte(400, 12.5);
    const detalhe = c.detalhe ? linhasDoTexto(medidor, colar(c.detalhe), utilCartao).slice(0, 2) : [];
    const dataRef = periodo(c.referencia, c.periodicidade);
    const h =
      padCartao +
      rotulo.length * 17 +
      8 +
      32 +
      (detalhe.length ? 4 + detalhe.length * 17 : 0) +
      10 +
      15 +
      padCartao;
    return { rotulo, valor, detalhe, dataRef, h };
  });
  const altCartoes = medidosCartoes.length ? Math.max(...medidosCartoes.map((x) => x.h)) : 0;

  // Títulos das explicações, numerados, em lista compacta.
  const pontos = q.blocos.slice(0, 6).map((b, i) => {
    medidor.font = fonte(500, 14);
    const linhas = linhasDoTexto(medidor, colar(b.titulo), util - 34).slice(0, 2);
    return { num: String(i + 1), linhas };
  });
  const altPontos = pontos.length
    ? 22 + pontos.reduce((acc, p) => acc + p.linhas.length * 20 + 8, 0)
    : 0;

  // Cálculo da altura total.
  const altura =
    MARGEM +
    14 + // traço verde
    22 + // eyebrow
    linhasTitulo.length * altTitulo +
    14 +
    linhasResposta.length * 25 +
    (altCartoes ? 22 + altCartoes : 0) +
    (altPontos ? 24 + altPontos : 0) +
    28 + // separador e rodapé
    22 +
    MARGEM;

  const escala = 2;
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(LARGURA * escala);
  canvas.height = Math.round(altura * escala);
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;

  ctx.scale(escala, escala);
  ctx.fillStyle = fundo;
  ctx.fillRect(0, 0, LARGURA, altura);
  ctx.strokeStyle = t.fio;
  ctx.lineWidth = 1;
  ctx.strokeRect(0.5, 0.5, LARGURA - 1, altura - 1);
  ctx.textBaseline = "top";

  let y = MARGEM;

  // Traço verde da marca.
  ctx.fillStyle = t.verde || t.series[0] || "#00853a";
  ctx.beginPath();
  ctx.roundRect(MARGEM, y, 48, 4, 2);
  ctx.fill();
  y += 14;

  // Sobretítulo.
  ctx.fillStyle = t.tinta3;
  ctx.font = fonte(600, 11.5);
  ctx.fillText(sobre, MARGEM, y);
  y += 22;

  // Título da pergunta.
  ctx.fillStyle = t.tinta;
  ctx.font = fonte(600, pxTitulo);
  for (const l of linhasTitulo) {
    ctx.fillText(l, MARGEM, y);
    y += altTitulo;
  }

  // Resposta direta.
  y += 14;
  ctx.fillStyle = t.tinta2;
  ctx.font = fonte(400, 17);
  for (const l of linhasResposta) {
    ctx.fillText(l, MARGEM, y);
    y += 25;
  }

  // Cartões de números-chave.
  if (medidosCartoes.length) {
    y += 22;
    medidosCartoes.forEach((c, idx) => {
      const x = MARGEM + idx * (largCartao + gapCartao);
      ctx.fillStyle = cartaoFundo;
      ctx.strokeStyle = borda;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.roundRect(x, y, largCartao, altCartoes, 14);
      ctx.fill();
      ctx.stroke();

      let cy = y + padCartao;
      ctx.fillStyle = t.tinta2;
      ctx.font = fonte(500, 12.5);
      for (const l of c.rotulo) {
        ctx.fillText(l, x + padCartao, cy);
        cy += 17;
      }
      cy += 8;
      // Reduz o tamanho do valor se for muito largo para o cartão.
      let pxVal = 26;
      ctx.font = fonte(600, pxVal);
      while (pxVal > 18 && ctx.measureText(c.valor).width > utilCartao) {
        pxVal -= 2;
        ctx.font = fonte(600, pxVal);
      }
      ctx.fillStyle = t.tinta;
      ctx.fillText(c.valor, x + padCartao, cy);
      cy += 32;

      if (c.detalhe.length) {
        cy += 4;
        ctx.fillStyle = t.tinta2;
        ctx.font = fonte(400, 12.5);
        for (const l of c.detalhe) {
          ctx.fillText(l, x + padCartao, cy);
          cy += 17;
        }
      }
      ctx.fillStyle = t.tinta3;
      ctx.font = fonte(400, 11.5);
      ctx.fillText(c.dataRef, x + padCartao, y + altCartoes - padCartao - 14);
    });
    y += altCartoes;
  }

  // Pontos principais da explicação.
  if (pontos.length) {
    y += 24;
    ctx.fillStyle = t.tinta3;
    ctx.font = fonte(600, 11);
    ctx.fillText("OS PONTOS PRINCIPAIS", MARGEM, y);
    y += 22;
    for (const p of pontos) {
      // Número em cápsula discreta.
      ctx.fillStyle = t.verdeClaro;
      ctx.beginPath();
      ctx.roundRect(MARGEM, y - 1, 22, 20, 6);
      ctx.fill();
      ctx.fillStyle = t.verde;
      ctx.font = fonte(600, 12);
      ctx.textAlign = "center";
      ctx.fillText(p.num, MARGEM + 11, y + 3);
      ctx.textAlign = "left";

      ctx.fillStyle = t.tinta;
      ctx.font = fonte(500, 14);
      let py = y;
      for (const l of p.linhas) {
        ctx.fillText(l, MARGEM + 32, py + 1);
        py += 20;
      }
      y = py + 8;
    }
  }

  // Rodapé com marca e endereço da pergunta.
  y += 20;
  ctx.strokeStyle = t.tinta3;
  ctx.globalAlpha = 0.35;
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(MARGEM, y);
  ctx.lineTo(LARGURA - MARGEM, y);
  ctx.stroke();
  ctx.globalAlpha = 1;
  y += 12;

  const xMarca = MARGEM;
  ctx.fillStyle = "#ffd400";
  ctx.beginPath();
  ctx.moveTo(xMarca + 8, y);
  ctx.lineTo(xMarca + 16, y + 8);
  ctx.lineTo(xMarca + 8, y + 16);
  ctx.lineTo(xMarca, y + 8);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = "#0b2a6f";
  ctx.beginPath();
  ctx.arc(xMarca + 8, y + 8, 4, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = t.tinta;
  ctx.font = fonte(600, 13);
  ctx.fillText("sacibras", xMarca + 24, y + 1);
  const nomeLarg = ctx.measureText("sacibras").width;
  ctx.fillStyle = t.tinta2;
  ctx.font = fonte(400, 13);
  ctx.fillText(`· ${__ENDERECO__}/pergunta/${q.id}/`, xMarca + 30 + nomeLarg, y + 1);

  return new Promise<Blob | null>((ok) => canvas.toBlob(ok, "image/png"));
}

/** Botões "Copiar imagem" e "PNG" para a barra de compartilhamento de uma pergunta. */
export function botoesImagemPergunta(
  obter: () => Pergunta | null,
  temaNome = "",
): HTMLButtonElement[] {
  const saida: HTMLButtonElement[] = [];

  if (typeof ClipboardItem !== "undefined" && navigator.clipboard?.write) {
    const copiar = el("button", "pilula", "Copiar imagem");
    copiar.type = "button";
    copiar.title = "Copiar o cartão-resumo desta pergunta para colar em um post";
    let volta = 0;
    const avisar = (texto: string): void => {
      copiar.textContent = texto;
      window.clearTimeout(volta);
      volta = window.setTimeout(() => (copiar.textContent = "Copiar imagem"), 1800);
    };
    copiar.addEventListener("click", () => {
      const q = obter();
      if (!q) return;
      const blob = pngDaPergunta(q, temaNome).then((b) => {
        if (!b) throw new Error("a imagem não saiu");
        return b;
      });
      navigator.clipboard
        .write([new ClipboardItem({ "image/png": blob })])
        .then(() => avisar("Imagem copiada ✓"))
        .catch(() => avisar("Não copiou: use o PNG"));
    });
    saida.push(copiar);
  }

  const png = el("button", "pilula", "Baixar PNG");
  png.type = "button";
  png.title = "Baixar o cartão-resumo desta pergunta em PNG";
  png.addEventListener("click", () => {
    const q = obter();
    if (!q) return;
    void pngDaPergunta(q, temaNome).then((blob) => {
      if (!blob) return;
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `sacibras-${q.id}.png`;
      a.click();
      window.setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    });
  });
  saida.push(png);
  return saida;
}
