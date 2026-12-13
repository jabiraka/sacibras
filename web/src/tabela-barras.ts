// "Barras": o ranking de uma coluna da tabela, uma barra por linha (Caio, 29/11/2026; refeita
// em 06/12/2026 para caber em quase toda tabela de números, como uma das vistas da lista
// "Ver como", `tabela-vistas.ts`). A lista "Coluna" escolhe o que se desenha; negativo vai
// para a esquerda do zero; o Brasil (ou o total) sai em verde, as outras em tinta neutra,
// como no ranking de "Brasil no mundo".
import "./tabela-barras.css";
import { linhasDoTexto, tema, type Desenho } from "./grafico";
import { numero } from "./formato";
import { el } from "./pecas";
import { listaSuspensa } from "./pontos";
import { eMedidor, LARGURA, type TabelaAberta } from "./tabela-export";
import { registrarVista, soNumeros } from "./tabela-vistas";
import type { LinhaTabela } from "./tipos";

const MAXIMO_DE_LINHAS = 40;

/** As colunas que dá para desenhar: com pelo menos três linhas de valor. */
function colunasComNumeros(t: TabelaAberta): number[] {
  return t.colunas
    .map((_, i) => i)
    .filter((i) => t.linhas.filter((l) => (l.valores[i] ?? null) !== null).length >= 3);
}

/** Cabe? Só número, de 3 a 40 linhas, uma unidade só (linhas de unidades diferentes não se
 *  comparam numa régua: "% da população" contra "milhões"), e uma coluna com 3 valores. */
function podeBarras(t: TabelaAberta): boolean {
  if (!soNumeros(t) || t.linhas.length < 3 || t.linhas.length > MAXIMO_DE_LINHAS) return false;
  if (new Set(t.linhas.map((l) => l.unidade)).size > 1) return false;
  return colunasComNumeros(t).length > 0;
}

/** A linha que sai em destaque: o Brasil ou o total. */
function eDestaque(l: LinhaTabela): boolean {
  return /^(brasil|total)\b/i.test(l.rotulo.trim());
}

/** A ordem da tabela é a que conta? Com grupos, com subitens recuados ("  dos quais") e
 *  quando os rótulos são anos, faixas ou décimos (começam com número, "Até", "De 1"...). */
function ordemNatural(linhas: LinhaTabela[]): boolean {
  if (linhas.some((l) => l.grupo || /^\s/.test(l.rotulo))) return true;
  const faixa = /^(\d|até\b|de \d|do \d|acima\b|mais de\b|menos de\b|a partir\b)/i;
  return linhas.filter((l) => faixa.test(l.rotulo.trim())).length >= linhas.length / 2;
}

interface Escolha {
  coluna: string;
  ordem: "maior" | "tabela";
}

/** A escolha de cada tabela, para valer de novo quando a pessoa troca o período. */
const ESCOLHAS = new Map<string, Escolha>();

interface Barra {
  l: LinhaTabela;
  v: number | null;
  texto: string;
  destaque: boolean;
  /** Grupo novo a partir desta linha (o título vai antes dela). */
  grupo: string;
}

interface Arranjo {
  barras: Barra[];
  min: number;
  max: number;
  /** Há linha em destaque? Então as outras saem em tinta neutra. */
  comDestaque: boolean;
}

function arranjar(t: TabelaAberta, i: number, ordem: Escolha["ordem"]): Arranjo {
  let linhas = [...t.linhas];
  if (ordem === "maior") {
    // Sem valor vai para o fim, na ordem em que estava.
    linhas = linhas
      .map((l, k) => ({ l, k, v: l.valores[i] ?? null }))
      .sort((a, b) => {
        if (a.v === null || b.v === null) return (a.v === null ? 1 : 0) - (b.v === null ? 1 : 0) || a.k - b.k;
        return b.v - a.v || a.k - b.k;
      })
      .map((x) => x.l);
  }
  let grupo = "";
  const barras = linhas.map((l): Barra => {
    const novo = ordem === "tabela" && l.grupo && l.grupo !== grupo ? l.grupo : "";
    grupo = l.grupo ?? "";
    const v = l.valores[i] ?? null;
    return { l, v, texto: v === null ? "–" : numero(v, l.casas), destaque: eDestaque(l), grupo: novo };
  });
  const vals = barras.map((b) => b.v).filter((v): v is number => v !== null);
  const comDestaque = barras.some((b) => b.destaque) && barras.some((b) => !b.destaque);
  return { barras, min: Math.min(0, ...vals), max: Math.max(0, ...vals), comDestaque };
}

/** Onde começa e quanto mede a barra, em fração do trilho; e onde fica o zero. */
function geometria(v: number, a: Arranjo): { zero: number; de: number; largura: number } {
  const total = a.max - a.min || 1;
  const zero = -a.min / total;
  const fim = (v - a.min) / total;
  return { zero, de: Math.min(zero, fim), largura: Math.abs(fim - zero) };
}

function nomeDaColuna(t: TabelaAberta, i: number): string {
  const c = t.colunas[i] ?? "";
  const u = t.linhas[0]?.unidade ?? "";
  const nome = u ? `${c} (${u})` : c;
  return t.subtitulo ? `${nome} · ${t.subtitulo}` : nome;
}

/** As barras na tela: a lista "Coluna", a ordem e uma linha por linha da tabela. */
function montarBarras(t: TabelaAberta): { no: HTMLElement; desenho: () => Desenho; sub: () => string } {
  const indices = colunasComNumeros(t);
  const natural = ordemNatural(t.linhas);
  const guardada = ESCOLHAS.get(t.id);
  let i = indices.find((k) => t.colunas[k] === guardada?.coluna) ?? indices[0] ?? 0;
  let ordem: Escolha["ordem"] = natural ? "tabela" : (guardada?.ordem ?? "maior");
  const lembrar = () => ESCOLHAS.set(t.id, { coluna: t.colunas[i] ?? "", ordem });

  const raiz = el("div", "barras-vista");
  const controles = el("div", "barras-controles");
  if (indices.length > 1) {
    const { caixa } = listaSuspensa(
      `barras-coluna-${t.id}`,
      "Coluna",
      indices.map((k) => ({ valor: String(k), rotulo: t.colunas[k] ?? "" })),
      String(i),
      (valor) => {
        i = Number(valor);
        lembrar();
        pintar();
      },
    );
    controles.append(caixa);
  }
  if (!natural) {
    const { caixa } = listaSuspensa(
      `barras-ordem-${t.id}`,
      "Ordem",
      [
        { valor: "maior", rotulo: "Maior primeiro" },
        { valor: "tabela", rotulo: "Da tabela" },
      ],
      ordem,
      (valor) => {
        ordem = valor === "tabela" ? "tabela" : "maior";
        lembrar();
        pintar();
      },
    );
    controles.append(caixa);
  }
  const lista = el("div", "barras-lista");
  if (controles.childElementCount) raiz.append(controles);
  else {
    const col = t.colunas[i] ?? "";
    const u = t.linhas[0]?.unidade ?? "";
    const rotuloUnidade = [col, u].filter(Boolean).join(" · ");
    if (rotuloUnidade) raiz.append(el("p", "barras-unidade", rotuloUnidade));
  }
  raiz.append(lista);

  const pintar = (): void => {
    const a = arranjar(t, i, ordem);
    lista.classList.toggle("com-destaque", a.comDestaque);
    const itens: HTMLElement[] = [];
    for (const b of a.barras) {
      if (b.grupo) itens.push(el("div", "barras-grupo", b.grupo));
      const linha = el("div", `barras-fila${b.destaque ? " destaque" : ""}${b.l.grupo ? " no-grupo" : ""}`);
      const nome = el("span", "barras-rotulo", b.l.rotulo.trim());
      if (/^\s/.test(b.l.rotulo)) nome.classList.add("recuo");
      const trilho = el("span", "barras-pista");
      if (a.min < 0) {
        const zero = el("i", "barras-zero");
        zero.style.left = `${geometria(0, a).zero * 100}%`;
        trilho.append(zero);
      }
      if (b.v !== null) {
        const g = geometria(b.v, a);
        const barra = el("i", `barras-barra${b.v < 0 ? " negativa" : ""}`);
        barra.style.left = `${g.de * 100}%`;
        barra.style.width = `${g.largura * 100}%`;
        trilho.append(barra);
      }
      linha.append(nome, trilho, el("span", "barras-numero", b.texto));
      linha.title = `${b.l.rotulo.trim()}: ${b.texto}`;
      itens.push(linha);
    }
    lista.replaceChildren(...itens);
  };
  pintar();
  return {
    no: raiz,
    desenho: () => desenhoDasBarras(arranjar(t, i, ordem)),
    sub: () => nomeDaColuna(t, i),
  };
}

/** As barras no canvas, como na tela: a mesma coluna, a mesma ordem, as cores do tema. */
function desenhoDasBarras(a: Arranjo): Desenho {
  const tm = tema();
  const css = getComputedStyle(document.documentElement);
  const cor = (nome: string, reserva: string) => css.getPropertyValue(nome).trim() || reserva;
  const verde = cor("--verde", tm.series[0] ?? tm.tinta);
  const verdeClaro = cor("--verde-claro", tm.faixa);
  const neutra = cor("--neutro-barra", tm.tinta3);
  const familia = getComputedStyle(document.body).fontFamily;
  const px = 15;
  const fonte = (peso: number) => `${peso} ${px}px ${familia}`;
  const medidor = eMedidor();
  const medir = (s: string, peso: number): number => {
    if (!medidor) return s.length * px * 0.55;
    medidor.font = fonte(peso);
    return medidor.measureText(s).width;
  };
  const nomes = a.barras.map((b) => b.l.rotulo.trim());
  const recuo = a.barras.map((b) => (/^\s/.test(b.l.rotulo) ? px : 0));
  const nomeW = Math.min(LARGURA * 0.4, Math.max(...nomes.map((s, k) => medir(s, 400) + (recuo[k] ?? 0)), 40) + 12);
  const valW = Math.max(...a.barras.map((b) => medir(b.texto, 600)), 20) + 12;
  const linhaAlt = Math.round(px * 1.3);
  const vao = Math.round(px * 0.7);
  const grupoAlt = Math.round(px * 2);
  const quebras = nomes.map((s, k) => {
    if (!medidor) return [s];
    medidor.font = fonte(400);
    return linhasDoTexto(medidor, s, nomeW - 12 - (recuo[k] ?? 0)).slice(0, 3);
  });
  const alturas = quebras.map((q) => Math.max(q.length * linhaAlt, px * 1.2) + vao);
  const grupos = a.barras.filter((b) => b.grupo).length;
  const h = Math.round(alturas.reduce((x, y) => x + y, 0) + grupos * grupoAlt + 4);
  const x1 = nomeW;
  const x2 = LARGURA - valW;
  const pista = x2 - x1 - 8;
  return {
    w: LARGURA,
    h,
    pintar: (ctx, x0, y0) => {
      ctx.textBaseline = "middle";
      let y = y0;
      const zeroX = x0 + x1 + pista * geometria(0, a).zero;
      a.barras.forEach((b, k) => {
        if (b.grupo) {
          ctx.textAlign = "left";
          ctx.font = fonte(600);
          ctx.fillStyle = tm.tinta;
          ctx.fillText(b.grupo, x0, y + grupoAlt / 2 + 2, LARGURA);
          y += grupoAlt;
        }
        const alt = alturas[k] ?? linhaAlt;
        const meio = y + alt / 2;
        if (b.destaque && a.comDestaque) {
          ctx.fillStyle = verdeClaro;
          ctx.fillRect(x0 - 4, y + 1, LARGURA + 8, alt - 2);
        }
        const q = quebras[k] ?? [];
        ctx.textAlign = "left";
        ctx.font = fonte(b.destaque ? 600 : 400);
        ctx.fillStyle = tm.tinta;
        q.forEach((s, j) =>
          ctx.fillText(s, x0 + (recuo[k] ?? 0), meio - ((q.length - 1) * linhaAlt) / 2 + j * linhaAlt),
        );
        if (a.min < 0) {
          ctx.fillStyle = tm.eixo;
          ctx.fillRect(Math.round(zeroX), y + 2, 1, alt - 4);
        }
        if (b.v !== null) {
          const g = geometria(b.v, a);
          ctx.fillStyle = a.comDestaque && !b.destaque ? neutra : verde;
          const larg = Math.max(pista * g.largura, 2);
          ctx.fillRect(x0 + x1 + pista * g.de, meio - px * 0.4, larg, px * 0.8);
        }
        ctx.textAlign = "right";
        ctx.font = fonte(600);
        ctx.fillStyle = tm.tinta;
        ctx.fillText(b.texto, x0 + LARGURA, meio);
        y += alt;
      });
      ctx.textAlign = "left";
    },
  };
}

registrarVista({
  id: "barras",
  rotulo: "Barras",
  pode: podeBarras,
  montar: montarBarras,
});
