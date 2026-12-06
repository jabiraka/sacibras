// "Evolução": a tabela cujas colunas são períodos, desenhada no tempo (Caio, 06/12/2026:
// "outras formas de visualizar o mesmo dado da tabela"). Uma vista de `tabela-vistas.ts`.
//
// - Dois períodos: inclinação (um segmento por linha, do primeiro ao último), com o valor nas
//   pontas; com mais de 8 linhas, halteres (uma linha por item, o antes e o depois no mesmo
//   eixo), que cabem a 390 px.
// - Três ou mais: linhas, até 6, com a lista ao lado dizendo o valor do período tocado; com
//   mais de 6, pequenos múltiplos no mesmo eixo (o Brasil ou o Total ao fundo, em cinza).
// - Unidades diferentes nunca no mesmo eixo: pequenos múltiplos, cada um com o seu.
// - Linhas com grupo ("O que passou pelo caixa") viram um quadro por grupo, cada um com o eixo dele.
// - Coluna que não é período ("Soma", "Acumulado") fica de fora, e o subtítulo diz isso.
//
// O mesmo desenho (`cena`) sai em SVG na tela e no canvas do PNG.
import "./tabela-evolucao.css";
import { linhasDoTexto, tema, type Desenho } from "./grafico";
import { numero } from "./formato";
import { el } from "./pecas";
import { eMedidor, LARGURA, type TabelaAberta } from "./tabela-export";
import { ePeriodo, registrarVista, soNumeros } from "./tabela-vistas";

// ------------------------------------------------------------------ o modelo

interface Serie {
  rotulo: string;
  valores: (number | null)[];
  casas: number;
  unidade: string;
  /** A unidade escrita na tabela (a de `unidade` pode vir do rótulo). */
  escrita: string;
  destaque: boolean;
}

interface Painel {
  titulo: string;
  series: Serie[];
  mesmaUnidade: boolean;
}

interface Modelo {
  periodos: string[];
  /** A posição de cada período, de 0 a 1 (proporcional aos anos quando todos são anos). */
  xs: number[];
  paineis: Painel[];
  fora: string[];
}

/** A ordem no tempo de um rótulo de período ("2024", "out/2026", "3º tri/2026", "2021–22"). */
function chave(p: string): number {
  const c = p.trim();
  const meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
  let m = /^(\d{4})$/.exec(c);
  if (m) return Number(m[1]);
  m = /^([a-zç]{3})\/(\d{2,4})$/i.exec(c);
  if (m) {
    const ano = Number(m[2]);
    return (ano < 100 ? 2000 + ano : ano) + Math.max(0, meses.indexOf((m[1] ?? "").toLowerCase())) / 12;
  }
  m = /^(\d)º tri\/(\d{4})$/.exec(c);
  if (m) return Number(m[2]) + (Number(m[1]) - 1) / 4;
  m = /^(\d{4})[–-]/.exec(c);
  return m ? Number(m[1]) : 0;
}

const DESTAQUE = /^(brasil|total)$/i;

/** A unidade da linha: a dela, ou "%" se o rótulo diz ("Recuperado, % da dívida"). */
function unidadeDe(rotulo: string, unidade: string): string {
  return unidade || (/%/.test(rotulo) ? "%" : "");
}

function modelo(t: TabelaAberta): Modelo {
  const idx = t.colunas.map((c, i) => (ePeriodo(c) ? i : -1)).filter((i) => i >= 0);
  idx.sort((a, b) => chave(t.colunas[a] ?? "") - chave(t.colunas[b] ?? ""));
  const periodos = idx.map((i) => t.colunas[i] ?? "");
  const fora = t.colunas.filter((c) => !ePeriodo(c));
  const anos = periodos.every((p) => /^\d{4}$/.test(p.trim()));
  const ks = periodos.map(chave);
  const k0 = ks[0] ?? 0;
  const span = (ks[ks.length - 1] ?? 1) - k0 || 1;
  const xs = periodos.map((_, i) =>
    anos ? ((ks[i] ?? 0) - k0) / span : periodos.length > 1 ? i / (periodos.length - 1) : 0,
  );
  const paineis: Painel[] = [];
  for (const l of t.linhas) {
    const titulo = l.grupo ?? "";
    let p = paineis[paineis.length - 1];
    if (!p || p.titulo !== titulo) {
      p = { titulo, series: [], mesmaUnidade: true };
      paineis.push(p);
    }
    p.series.push({
      rotulo: l.rotulo.trim(),
      valores: idx.map((i) => l.valores[i] ?? null),
      casas: l.casas,
      unidade: unidadeDe(l.rotulo, l.unidade),
      escrita: l.unidade,
      destaque: DESTAQUE.test(l.rotulo.trim()),
    });
  }
  for (const p of paineis) {
    p.series = p.series.filter((s) => s.valores.some((v) => v !== null));
    p.mesmaUnidade = new Set(p.series.map((s) => s.unidade)).size <= 1;
  }
  return { periodos, xs, paineis: paineis.filter((p) => p.series.length), fora };
}

function podeEvolucao(t: TabelaAberta): boolean {
  if (!soNumeros(t) || t.linhas.length > 40) return false;
  const idx = t.colunas.map((c, i) => (ePeriodo(c) ? i : -1)).filter((i) => i >= 0);
  if (idx.length < 2) return false;
  // Só faixas ("2003–04", "2005–07"): são episódios separados (os ciclos da Selic), e uma
  // linha de um ao outro sugeriria uma série que não existe.
  if (idx.every((i) => /[–-]/.test(t.colunas[i] ?? ""))) return false;
  return t.linhas.some((l) => idx.filter((i) => (l.valores[i] ?? null) !== null).length >= 2);
}

// ------------------------------------------------------------------ a cena (SVG e canvas)

type Cor = "tinta" | "tinta-2" | "tinta-3" | "eixo" | "fio" | "superficie" | `serie-${number}`;

type Prim =
  | { k: "linha"; pts: [number, number][]; cor: Cor; larg: number; tracejado?: boolean }
  | { k: "ponto"; x: number; y: number; r: number; cor: Cor; vazio?: boolean }
  | {
      k: "texto";
      x: number;
      y: number;
      s: string;
      cor: Cor;
      px: number;
      peso: number;
      ancora: "start" | "end" | "middle";
    };

/** Onde o toque escolhe o período, num gráfico de linhas. */
interface Alvo {
  painel: number;
  x0: number;
  x1: number;
  y0: number;
  y1: number;
  xs: number[];
}

interface Cena {
  h: number;
  prims: Prim[];
  alvos: Alvo[];
}

interface Medida {
  f: number;
  familia: string;
  medidor: CanvasRenderingContext2D | null;
}

function largura(m: Medida, s: string, px: number, peso: number): number {
  if (!m.medidor) return s.length * px * 0.55;
  m.medidor.font = `${peso} ${px}px ${m.familia}`;
  return m.medidor.measureText(s).width;
}

function quebrar(m: Medida, s: string, px: number, peso: number, w: number, max = 6): string[] {
  if (!m.medidor) return [s];
  m.medidor.font = `${peso} ${px}px ${m.familia}`;
  const q = linhasDoTexto(m.medidor, s, Math.max(w, 30));
  if (q.length <= max) return q;
  const cortadas = q.slice(0, max);
  cortadas[max - 1] = `${cortadas[max - 1] ?? ""}…`;
  return cortadas;
}

/** Marcas "redondas" do eixo entre `min` e `max`. */
function marcas(min: number, max: number, n = 4): { lo: number; hi: number; ticks: number[]; casas: number } {
  if (min === max) {
    const d = Math.abs(min) * 0.1 || 1;
    min -= d;
    max += d;
  }
  const bruto = (max - min) / n;
  const p = 10 ** Math.floor(Math.log10(bruto));
  const r = bruto / p;
  const passo = (r < 1.5 ? 1 : r < 3 ? 2 : r < 7 ? 5 : 10) * p;
  const lo = Math.floor(min / passo + 1e-9) * passo;
  const hi = Math.ceil(max / passo - 1e-9) * passo;
  const ticks: number[] = [];
  for (let v = lo; v <= hi + passo / 2; v += passo) ticks.push(Math.abs(v) < passo / 1e6 ? 0 : v);
  return { lo, hi, ticks, casas: Math.max(0, -Math.floor(Math.log10(passo) + 1e-9)) };
}

function limites(series: Serie[]): [number, number] {
  const v = series.flatMap((s) => s.valores.filter((x): x is number => x !== null));
  return [Math.min(...v), Math.max(...v)];
}

const fmt = (v: number | null | undefined, casas: number): string =>
  v === null || v === undefined ? "–" : numero(v, casas);

/** A cor de cada série num painel: o Brasil ou o Total em tinta, as outras na paleta. */
function cores(series: Serie[], poucas: boolean): Cor[] {
  let k = 0;
  return series.map((s): Cor => {
    if (s.destaque) return "tinta";
    if (!poucas) return "tinta-3";
    return `serie-${(k++ % 6) + 1}`;
  });
}

/** Desloca os rótulos para não se sobreporem, dentro de [topo, fundo]. */
function afastar(desejado: number[], alturas: number[], topo: number, fundo: number): number[] {
  const ordem = desejado.map((y, i) => ({ y, i })).sort((a, b) => a.y - b.y);
  const pos = new Array<number>(desejado.length).fill(0);
  let ult = -Infinity;
  for (const o of ordem) {
    const meia = (alturas[o.i] ?? 0) / 2;
    const y = Math.max(o.y, ult + meia, topo + meia);
    pos[o.i] = y;
    ult = y + meia;
  }
  // Se passou do fundo, empurra de volta para cima.
  let lim = fundo;
  for (const o of [...ordem].reverse()) {
    const meia = (alturas[o.i] ?? 0) / 2;
    const y = Math.min(pos[o.i] ?? 0, lim - meia);
    pos[o.i] = y;
    lim = y - meia;
  }
  return pos;
}

/** Inclinação: dois períodos, até 8 linhas. */
function inclinacao(m: Medida, mod: Modelo, p: Painel, w: number, y0: number, out: Prim[]): number | null {
  const f = m.f;
  const [a, b] = [0, mod.periodos.length - 1];
  const ser = p.series;
  const cor = cores(ser, ser.length <= 6);
  const textoA = ser.map((s) => fmt(s.valores[a], s.casas));
  const textoB = ser.map((s) => fmt(s.valores[b], s.casas));
  const wA = Math.max(...textoA.map((s) => largura(m, s, f, 600)), largura(m, mod.periodos[a] ?? "", f, 600) / 2) + 8;
  const wB = Math.max(...textoB.map((s) => largura(m, s, f, 600))) + 8;
  const wRotMax = Math.max(...ser.map((s) => largura(m, s.rotulo, f, s.destaque ? 700 : 400)));
  const meio = Math.max(70, Math.min(420, w - wA - wB - wRotMax - 24, w * 0.5));
  const x1 = wA + 6;
  const x2 = x1 + meio;
  const xr = x2 + 12 + wB;
  const wRot = w - xr - 2;
  const linhaAlt = f * 1.3;
  const rots = ser.map((s) => quebrar(m, s.rotulo, f, s.destaque ? 700 : 400, wRot, 9));
  // Rótulo que quebra em mais de duas linhas não cabe ao lado: halteres.
  if (rots.some((q) => q.length > 2)) return null;
  const alturas = rots.map((q) => q.length * linhaAlt + 4);
  const cab = f * 1.8;
  const altura = Math.max(170, alturas.reduce((x, y) => x + y, 0) * 1.5);
  const topo = y0 + cab + f * 0.6;
  const fundo = topo + altura;
  const [vmin, vmax] = limites(ser);
  const lo = vmin;
  const span = vmax - lo || 1;
  const y = (v: number) => fundo - ((v - lo) / span) * (fundo - topo);
  out.push({ k: "texto", x: x1, y: y0 + cab / 2, s: mod.periodos[a] ?? "", cor: "tinta-2", px: f, peso: 600, ancora: "middle" });
  out.push({ k: "texto", x: x2, y: y0 + cab / 2, s: mod.periodos[b] ?? "", cor: "tinta-2", px: f, peso: 600, ancora: "middle" });
  out.push({ k: "linha", pts: [[x1, topo - 4], [x1, fundo + 4]], cor: "fio", larg: 1 });
  out.push({ k: "linha", pts: [[x2, topo - 4], [x2, fundo + 4]], cor: "fio", larg: 1 });
  if (vmin < 0 && vmax > 0) {
    out.push({ k: "linha", pts: [[x1 - 4, y(0)], [x2 + 4, y(0)]], cor: "eixo", larg: 1.2, tracejado: true });
  }
  const ya = ser.map((s) => y(s.valores[a] ?? s.valores[b] ?? 0));
  const yb = ser.map((s) => y(s.valores[b] ?? s.valores[a] ?? 0));
  const posA = afastar(ya, ser.map(() => linhaAlt), topo - f, fundo + f);
  const posB = afastar(yb, alturas, topo - f, fundo + f);
  // Os destacados por último, por cima.
  const ordem = ser.map((_, i) => i).sort((i, j) => Number(ser[i]?.destaque) - Number(ser[j]?.destaque));
  for (const i of ordem) {
    const s = ser[i];
    if (!s) continue;
    const c = cor[i] ?? "tinta";
    const va = s.valores[a];
    const vb = s.valores[b];
    if (va !== null && va !== undefined && vb !== null && vb !== undefined) {
      out.push({ k: "linha", pts: [[x1, ya[i] ?? 0], [x2, yb[i] ?? 0]], cor: c, larg: s.destaque ? 3 : 2 });
    }
    if (va !== null && va !== undefined) out.push({ k: "ponto", x: x1, y: ya[i] ?? 0, r: 3.5, cor: c });
    if (vb !== null && vb !== undefined) out.push({ k: "ponto", x: x2, y: yb[i] ?? 0, r: 3.5, cor: c });
  }
  ser.forEach((s, i) => {
    const peso = s.destaque ? 700 : 600;
    // Rótulo deslocado: um fio curto liga o ponto ao número.
    if (Math.abs((posA[i] ?? 0) - (ya[i] ?? 0)) > 2 && s.valores[a] !== null) {
      out.push({ k: "linha", pts: [[x1 - 4, ya[i] ?? 0], [x1 - 10, posA[i] ?? 0]], cor: "tinta-3", larg: 1 });
    }
    out.push({ k: "texto", x: x1 - 12, y: posA[i] ?? 0, s: textoA[i] ?? "", cor: "tinta", px: f, peso, ancora: "end" });
    const yb0 = (posB[i] ?? 0) - (((rots[i]?.length ?? 1) - 1) * linhaAlt) / 2;
    if (Math.abs(yb0 - (yb[i] ?? 0)) > 2 && s.valores[b] !== null) {
      out.push({ k: "linha", pts: [[x2 + 4, yb[i] ?? 0], [x2 + 10, yb0]], cor: "tinta-3", larg: 1 });
    }
    out.push({ k: "texto", x: x2 + 13, y: yb0, s: textoB[i] ?? "", cor: "tinta", px: f, peso, ancora: "start" });
    (rots[i] ?? []).forEach((q, j) =>
      out.push({
        k: "texto",
        x: xr + 4,
        y: yb0 + j * linhaAlt,
        s: q,
        cor: s.destaque ? "tinta" : "tinta-2",
        px: f,
        peso: s.destaque ? 700 : 400,
        ancora: "start",
      }),
    );
  });
  const ultimo = Math.max(fundo + f, ...posB.map((v, i) => v + (alturas[i] ?? 0) / 2), ...posA.map((v) => v + linhaAlt / 2));
  return ultimo - y0;
}

/** Halteres: dois períodos, muitas linhas. Uma linha por item, o antes (vazio) e o depois (cheio). */
function halteres(m: Medida, mod: Modelo, p: Painel, w: number, y0: number, out: Prim[]): number {
  const f = m.f;
  const [a, b] = [0, mod.periodos.length - 1];
  const ser = p.series;
  const [vmin, vmax] = limites(ser);
  const lo = Math.min(0, vmin);
  const hi = Math.max(0, vmax);
  const textos = ser.map((s) => `${fmt(s.valores[a], s.casas)} → ${fmt(s.valores[b], s.casas)}`);
  const wV = Math.max(...textos.map((s) => largura(m, s, f, 600))) + 12;
  const x0 = 6;
  const x1 = w - wV;
  const x = (v: number) => x0 + ((v - lo) / (hi - lo || 1)) * (x1 - x0 - 6);
  // A legenda: ○ primeiro período, ● último.
  let y = y0 + f * 0.8;
  out.push({ k: "ponto", x: x0 + 4, y, r: 4, cor: "tinta-3", vazio: true });
  out.push({ k: "texto", x: x0 + 14, y, s: mod.periodos[a] ?? "", cor: "tinta-2", px: f, peso: 400, ancora: "start" });
  const xl = x0 + 24 + largura(m, mod.periodos[a] ?? "", f, 400) + 10;
  out.push({ k: "ponto", x: xl, y, r: 4, cor: "serie-1" });
  out.push({ k: "texto", x: xl + 10, y, s: mod.periodos[b] ?? "", cor: "tinta-2", px: f, peso: 400, ancora: "start" });
  y += f * 1.8;
  const topo = y;
  const linhaAlt = f * 1.3;
  ser.forEach((s, i) => {
    const q = quebrar(m, s.rotulo, f, s.destaque ? 700 : 400, w - 4);
    q.forEach((t, j) =>
      out.push({ k: "texto", x: 0, y: y + j * linhaAlt, s: t, cor: "tinta", px: f, peso: s.destaque ? 700 : 400, ancora: "start" }),
    );
    y += q.length * linhaAlt - f * 0.25;
    const ym = y + f * 0.3;
    out.push({ k: "linha", pts: [[x0, ym], [x1 - 6, ym]], cor: "fio", larg: 1 });
    const va = s.valores[a];
    const vb = s.valores[b];
    if (va !== null && va !== undefined && vb !== null && vb !== undefined) {
      out.push({ k: "linha", pts: [[x(va), ym], [x(vb), ym]], cor: s.destaque ? "tinta" : "serie-1", larg: 2.5 });
    }
    if (va !== null && va !== undefined) out.push({ k: "ponto", x: x(va), y: ym, r: 4, cor: "tinta-3", vazio: true });
    if (vb !== null && vb !== undefined) out.push({ k: "ponto", x: x(vb), y: ym, r: 4, cor: s.destaque ? "tinta" : "serie-1" });
    out.push({ k: "texto", x: w, y: ym, s: textos[i] ?? "", cor: "tinta", px: f, peso: 600, ancora: "end" });
    y += f * 2.1;
  });
  if (lo < 0) {
    out.push({ k: "linha", pts: [[x(0), topo - 2], [x(0), y - f * 0.6]], cor: "eixo", larg: 1.2, tracejado: true });
  }
  return y - y0;
}

/** O eixo vertical, as grades e os períodos embaixo; devolve a função de y. */
function eixos(
  m: Medida,
  mod: Modelo,
  lo: number,
  hi: number,
  ticks: number[],
  casas: number,
  caixa: { x0: number; x1: number; topo: number; fundo: number },
  out: Prim[],
  rotulosX: "todos" | "pontas",
): (v: number) => number {
  const f = m.f;
  const fx = f * 0.88;
  const { x0, x1, topo, fundo } = caixa;
  const y = (v: number) => fundo - ((v - lo) / (hi - lo || 1)) * (fundo - topo);
  for (const t of ticks) {
    const zero = t === 0 && lo < 0;
    out.push({ k: "linha", pts: [[x0, y(t)], [x1, y(t)]], cor: zero ? "eixo" : "fio", larg: zero ? 1.4 : 1 });
    out.push({ k: "texto", x: x0 - 6, y: y(t), s: numero(t, casas), cor: "tinta-3", px: fx, peso: 400, ancora: "end" });
  }
  const px = (i: number) => x0 + (mod.xs[i] ?? 0) * (x1 - x0);
  // Os períodos embaixo, sem se sobreporem (pula os que não cabem; as pontas sempre).
  const n = mod.periodos.length;
  let ultimoFim = -Infinity;
  const fimDireito = px(n - 1) - largura(m, mod.periodos[n - 1] ?? "", fx, 400) / 2;
  mod.periodos.forEach((p, i) => {
    if (rotulosX === "pontas" && i !== 0 && i !== n - 1) return;
    const wl = largura(m, p, fx, 400);
    const cx = px(i);
    const ini = cx - wl / 2;
    if (i !== n - 1 && (ini < ultimoFim + 8 || cx + wl / 2 > fimDireito - 8) && i !== 0) return;
    out.push({ k: "texto", x: cx, y: fundo + fx * 1.45, s: p, cor: "tinta-3", px: fx, peso: 400, ancora: "middle" });
    ultimoFim = cx + wl / 2;
  });
  return y;
}

/** Linhas: três ou mais períodos, até 6 séries na mesma unidade. A lista embaixo diz o valor
 *  de cada uma no período escolhido (o último, ou o que a pessoa tocou). */
function linhas(
  m: Medida,
  mod: Modelo,
  p: Painel,
  w: number,
  y0: number,
  sel: number,
  out: Prim[],
  alvos: Alvo[],
  ip: number,
): number {
  const f = m.f;
  const ser = p.series;
  const cor = cores(ser, true);
  const [vmin, vmax] = limites(ser);
  const { lo, hi, ticks, casas } = marcas(vmin, vmax);
  const wTick = Math.max(...ticks.map((t) => largura(m, numero(t, casas), f * 0.88, 400))) + 10;
  const wUlt = largura(m, mod.periodos[mod.periodos.length - 1] ?? "", f * 0.88, 400) / 2;
  const caixa = {
    x0: wTick,
    x1: w - Math.max(8, wUlt),
    topo: y0 + f * 0.6,
    fundo: y0 + f * 0.6 + Math.max(150, Math.min(250, w * 0.42)),
  };
  const y = eixos(m, mod, lo, hi, ticks, casas, caixa, out, "todos");
  const px = (i: number) => caixa.x0 + (mod.xs[i] ?? 0) * (caixa.x1 - caixa.x0);
  out.push({ k: "linha", pts: [[px(sel), caixa.topo], [px(sel), caixa.fundo]], cor: "eixo", larg: 1, tracejado: true });
  const ordem = ser.map((_, i) => i).sort((i, j) => Number(ser[i]?.destaque) - Number(ser[j]?.destaque));
  for (const i of ordem) {
    const s = ser[i];
    if (!s) continue;
    const c = cor[i] ?? "tinta";
    let trecho: [number, number][] = [];
    const fechar = () => {
      if (trecho.length > 1) out.push({ k: "linha", pts: trecho, cor: c, larg: s.destaque ? 3 : 2 });
      trecho = [];
    };
    s.valores.forEach((v, k) => {
      if (v === null) return fechar();
      trecho.push([px(k), y(v)]);
    });
    fechar();
    s.valores.forEach((v, k) => {
      if (v !== null) out.push({ k: "ponto", x: px(k), y: y(v), r: k === sel ? 4.5 : 2.5, cor: c });
    });
  }
  alvos.push({ painel: ip, x0: caixa.x0 - 10, x1: caixa.x1 + 10, y0: caixa.topo, y1: caixa.fundo + f * 1.6, xs: mod.xs.map((_, i) => px(i)) });
  // A lista: traço da cor, rótulo, valor no período escolhido.
  let yl = caixa.fundo + f * 2.6;
  const periodo = mod.periodos[sel] ?? "";
  out.push({ k: "texto", x: w, y: yl, s: periodo, cor: "tinta-2", px: f, peso: 600, ancora: "end" });
  yl += f * 1.5;
  const valores = ser.map((s) => fmt(s.valores[sel], s.casas));
  const wV = Math.max(...valores.map((v) => largura(m, v, f, 700)), largura(m, periodo, f, 600)) + 12;
  const linhaAlt = f * 1.3;
  ser.forEach((s, i) => {
    const q = quebrar(m, s.rotulo, f, s.destaque ? 700 : 400, w - 26 - wV);
    const c = cor[i] ?? "tinta";
    out.push({ k: "linha", pts: [[0, yl], [16, yl]], cor: c, larg: s.destaque ? 3.5 : 3 });
    q.forEach((t, j) =>
      out.push({ k: "texto", x: 24, y: yl + j * linhaAlt, s: t, cor: "tinta", px: f, peso: s.destaque ? 700 : 400, ancora: "start" }),
    );
    out.push({ k: "texto", x: w, y: yl, s: valores[i] ?? "", cor: "tinta", px: f, peso: s.destaque ? 700 : 600, ancora: "end" });
    yl += q.length * linhaAlt + f * 0.5;
  });
  return yl - y0;
}

/** Pequenos múltiplos: um quadrinho por linha. `proprio`: cada um com o seu eixo (unidades
 *  diferentes); senão todos no mesmo, com o Brasil ou o Total ao fundo. */
function multiplos(m: Medida, mod: Modelo, p: Painel, w: number, y0: number, proprio: boolean, out: Prim[]): number {
  const f = m.f;
  const ser = p.series;
  const gap = f * 1.2;
  const minW = f * 11.5;
  const cols = Math.max(1, Math.min(ser.length, Math.floor((w + gap) / (minW + gap)), 6));
  const cw = (w - gap * (cols - 1)) / cols;
  const fundoRef = proprio ? undefined : ser.find((s) => s.destaque);
  let y = y0;
  if (fundoRef) {
    out.push({ k: "linha", pts: [[0, y + f * 0.6], [16, y + f * 0.6]], cor: "eixo", larg: 2.5 });
    out.push({ k: "texto", x: 22, y: y + f * 0.6, s: `${fundoRef.rotulo}, em cinza`, cor: "tinta-2", px: f * 0.92, peso: 400, ancora: "start" });
    y += f * 2;
  }
  const global = limites(ser);
  const linhaAlt = f * 1.2;
  const sparkH = f * 3.6;
  const n = mod.periodos.length;
  for (let r = 0; r < ser.length; r += cols) {
    const fila = ser.slice(r, r + cols);
    const titulos = fila.map((s) => {
      const nome = proprio && s.escrita ? `${s.rotulo} (${s.escrita})` : s.rotulo;
      return quebrar(m, nome, f * 0.92, s.destaque ? 700 : 600, cw);
    });
    const tituloH = Math.max(...titulos.map((q) => q.length)) * linhaAlt;
    fila.forEach((s, c) => {
      const x0 = c * (cw + gap);
      const q = titulos[c] ?? [];
      q.forEach((t, j) =>
        out.push({ k: "texto", x: x0, y: y + linhaAlt / 2 + j * linhaAlt, s: t, cor: "tinta", px: f * 0.92, peso: s.destaque ? 700 : 600, ancora: "start" }),
      );
      const yv = y + tituloH + f * 0.75;
      const primeiro = s.valores.findIndex((v) => v !== null);
      let ultimo = -1;
      s.valores.forEach((v, k) => {
        if (v !== null) ultimo = k;
      });
      const valorTxt =
        primeiro === ultimo
          ? fmt(s.valores[ultimo], s.casas)
          : `${fmt(s.valores[primeiro], s.casas)} → ${fmt(s.valores[ultimo], s.casas)}`;
      out.push({ k: "texto", x: x0, y: yv, s: valorTxt, cor: "tinta", px: f, peso: 700, ancora: "start" });
      const topo = yv + f * 1.0;
      const fundo = topo + sparkH;
      const [vmin, vmax] = proprio ? limites([s]) : global;
      const folga = (vmax - vmin) * 0.08 || Math.abs(vmax) * 0.1 || 1;
      const lo = vmin - folga;
      const hi = vmax + folga;
      const xi = (k: number) => x0 + 5 + (mod.xs[k] ?? 0) * (cw - 10);
      const yi = (v: number) => fundo - ((v - lo) / (hi - lo)) * (fundo - topo);
      out.push({ k: "linha", pts: [[x0, fundo + 3], [x0 + cw, fundo + 3]], cor: "fio", larg: 1 });
      if (lo < 0 && hi > 0) out.push({ k: "linha", pts: [[x0, yi(0)], [x0 + cw, yi(0)]], cor: "eixo", larg: 1.2, tracejado: true });
      const traco = (serie: Serie, cor: Cor, larg: number) => {
        let pts: [number, number][] = [];
        const fechar = () => {
          if (pts.length > 1) out.push({ k: "linha", pts, cor, larg });
          pts = [];
        };
        serie.valores.forEach((v, k) => (v === null ? fechar() : pts.push([xi(k), yi(v)])));
        fechar();
      };
      if (fundoRef && fundoRef !== s) traco(fundoRef, "eixo", 2);
      const cor: Cor = s.destaque ? "tinta" : "serie-1";
      traco(s, cor, 2);
      if (primeiro >= 0) out.push({ k: "ponto", x: xi(primeiro), y: yi(s.valores[primeiro] ?? 0), r: 2.5, cor });
      if (ultimo >= 0) out.push({ k: "ponto", x: xi(ultimo), y: yi(s.valores[ultimo] ?? 0), r: 3.5, cor });
      const fx = f * 0.8;
      out.push({ k: "texto", x: x0 + 2, y: fundo + fx * 1.3, s: mod.periodos[0] ?? "", cor: "tinta-3", px: fx, peso: 400, ancora: "start" });
      out.push({ k: "texto", x: x0 + cw - 2, y: fundo + fx * 1.3, s: mod.periodos[n - 1] ?? "", cor: "tinta-3", px: fx, peso: 400, ancora: "end" });
    });
    y += tituloH + f * 1.75 + sparkH + f * 2.2 + gap * 0.4;
  }
  return y - y0;
}

function cena(m: Medida, mod: Modelo, w: number, sel: number[]): Cena {
  const prims: Prim[] = [];
  const alvos: Alvo[] = [];
  const f = m.f;
  let y = 2;
  const varios = mod.paineis.length > 1;
  mod.paineis.forEach((p, ip) => {
    if (varios && p.titulo) {
      const q = quebrar(m, p.titulo, f, 700, w);
      q.forEach((t, j) => prims.push({ k: "texto", x: 0, y: y + f * 0.7 + j * f * 1.3, s: t, cor: "tinta", px: f, peso: 700, ancora: "start" }));
      y += q.length * f * 1.3 + f * 0.6;
    }
    const dois = mod.periodos.length === 2;
    let h: number;
    if (!p.mesmaUnidade) h = multiplos(m, mod, p, w, y, true, prims);
    else if (dois) h = (p.series.length <= 8 ? inclinacao(m, mod, p, w, y, prims) : null) ?? halteres(m, mod, p, w, y, prims);
    else if (p.series.length <= 6) h = linhas(m, mod, p, w, y, sel[ip] ?? mod.periodos.length - 1, prims, alvos, ip);
    else h = multiplos(m, mod, p, w, y, false, prims);
    y += h + (ip < mod.paineis.length - 1 ? f * 1.8 : 0);
  });
  return { h: Math.ceil(y + 4), prims, alvos };
}

// ------------------------------------------------------------------ SVG e canvas

const NS = "http://www.w3.org/2000/svg";

function svgDa(c: Cena, w: number, familia: string): SVGSVGElement {
  const svg = document.createElementNS(NS, "svg");
  svg.setAttribute("width", String(w));
  svg.setAttribute("height", String(c.h));
  svg.setAttribute("viewBox", `0 0 ${w} ${c.h}`);
  svg.style.fontFamily = familia;
  const no = (tag: string, at: Record<string, string | number>) => {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(at)) e.setAttribute(k, String(v));
    svg.append(e);
    return e;
  };
  for (const p of c.prims) {
    if (p.k === "linha") {
      no("polyline", {
        points: p.pts.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" "),
        fill: "none",
        stroke: `var(--${p.cor})`,
        "stroke-width": p.larg,
        "stroke-linejoin": "round",
        "stroke-linecap": "round",
        ...(p.tracejado ? { "stroke-dasharray": "4 4" } : {}),
      });
    } else if (p.k === "ponto") {
      no("circle", {
        cx: p.x.toFixed(1),
        cy: p.y.toFixed(1),
        r: p.r,
        fill: p.vazio ? "var(--superficie)" : `var(--${p.cor})`,
        stroke: p.vazio ? `var(--${p.cor})` : "var(--superficie)",
        "stroke-width": p.vazio ? 1.8 : 1,
      });
    } else {
      const t = no("text", {
        x: p.x.toFixed(1),
        y: p.y.toFixed(1),
        fill: `var(--${p.cor})`,
        "font-size": p.px,
        "font-weight": p.peso,
        "text-anchor": p.ancora,
        "dominant-baseline": "central",
      });
      t.textContent = p.s;
    }
  }
  return svg;
}

function corDoTema(c: Cor): string {
  const tm = tema();
  const m = /^serie-(\d)$/.exec(c);
  if (m) return tm.series[(Number(m[1]) - 1) % 6] ?? tm.tinta;
  const mapa: Record<string, string> = {
    tinta: tm.tinta,
    "tinta-2": tm.tinta2,
    "tinta-3": tm.tinta3,
    eixo: tm.eixo,
    fio: tm.fio,
    superficie: tm.superficie,
  };
  return mapa[c] ?? tm.tinta;
}

function pintarCena(ctx: CanvasRenderingContext2D, c: Cena, x0: number, y0: number, familia: string): void {
  ctx.save();
  ctx.lineJoin = "round";
  ctx.lineCap = "round";
  for (const p of c.prims) {
    if (p.k === "linha") {
      ctx.strokeStyle = corDoTema(p.cor);
      ctx.lineWidth = p.larg;
      ctx.setLineDash(p.tracejado ? [4, 4] : []);
      ctx.beginPath();
      p.pts.forEach(([x, y], i) => (i ? ctx.lineTo(x0 + x, y0 + y) : ctx.moveTo(x0 + x, y0 + y)));
      ctx.stroke();
    } else if (p.k === "ponto") {
      ctx.setLineDash([]);
      ctx.beginPath();
      ctx.arc(x0 + p.x, y0 + p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = p.vazio ? corDoTema("superficie") : corDoTema(p.cor);
      ctx.fill();
      ctx.lineWidth = p.vazio ? 1.8 : 1;
      ctx.strokeStyle = p.vazio ? corDoTema(p.cor) : corDoTema("superficie");
      ctx.stroke();
    } else {
      ctx.font = `${p.peso} ${p.px}px ${familia}`;
      ctx.fillStyle = corDoTema(p.cor);
      ctx.textAlign = p.ancora === "start" ? "left" : p.ancora === "end" ? "right" : "center";
      ctx.textBaseline = "middle";
      ctx.fillText(p.s, x0 + p.x, y0 + p.y);
    }
  }
  ctx.restore();
}

// ------------------------------------------------------------------ a vista

function subtitulo(t: TabelaAberta, mod: Modelo): string {
  if (!mod.fora.length) return t.subtitulo;
  const sem = `sem ${mod.fora.length > 1 ? "as colunas" : "a coluna"} ${mod.fora.map((c) => `“${c}”`).join(", ")}`;
  return t.subtitulo ? `${t.subtitulo}; ${sem}` : sem.charAt(0).toUpperCase() + sem.slice(1);
}

function montarEvolucao(t: TabelaAberta) {
  const mod = modelo(t);
  const familia = () => getComputedStyle(document.body).fontFamily;
  const raiz = el("div", "tabela-evolucao");
  const palco = el("div", "evolucao-palco");
  raiz.append(palco);
  if (mod.fora.length) {
    raiz.append(el("p", "evolucao-fora", `Sem ${mod.fora.length > 1 ? "as colunas" : "a coluna"} ${mod.fora.map((c) => `“${c}”`).join(", ")}.`));
  }
  const sel = mod.paineis.map(() => mod.periodos.length - 1);
  let atual: Cena | null = null;
  let larguraAtual = 0;
  const desenhar = (): void => {
    const w = Math.floor(palco.clientWidth);
    if (w < 40) return;
    larguraAtual = w;
    const m: Medida = { f: w < 520 ? 12.5 : 13, familia: familia(), medidor: eMedidor() };
    atual = cena(m, mod, w, sel);
    const svg = svgDa(atual, w, m.familia);
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", t.titulo);
    palco.replaceChildren(svg);
  };
  const tocar = (ev: PointerEvent): void => {
    if (!atual) return;
    const caixa = palco.getBoundingClientRect();
    const x = ev.clientX - caixa.left;
    const y = ev.clientY - caixa.top;
    const alvo = atual.alvos.find((a) => x >= a.x0 && x <= a.x1 && y >= a.y0 && y <= a.y1);
    if (!alvo) return;
    let melhor = 0;
    alvo.xs.forEach((xx, i) => {
      if (Math.abs(xx - x) < Math.abs((alvo.xs[melhor] ?? 0) - x)) melhor = i;
    });
    if (sel[alvo.painel] === melhor) return;
    sel[alvo.painel] = melhor;
    desenhar();
  };
  palco.addEventListener("pointermove", tocar);
  palco.addEventListener("pointerdown", tocar);
  new ResizeObserver(() => {
    if (Math.floor(palco.clientWidth) !== larguraAtual) desenhar();
  }).observe(palco);
  requestAnimationFrame(desenhar);
  return {
    no: raiz,
    desenho: (): Desenho => {
      const m: Medida = { f: 15, familia: familia(), medidor: eMedidor() };
      const c = cena(m, mod, LARGURA, sel);
      return { w: LARGURA, h: c.h, pintar: (ctx, x0, y0) => pintarCena(ctx, c, x0, y0, m.familia) };
    },
    sub: () => subtitulo(t, mod),
  };
}

registrarVista({
  id: "evolucao",
  rotulo: "Evolução",
  pode: podeEvolucao,
  montar: montarEvolucao,
});
