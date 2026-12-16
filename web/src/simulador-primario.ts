// Equilibre o primário de 2027 (Caio, 13/12/2026: "colocar uma simulação pra balancear o
// primário, onde a pessoa escolhe algumas propostas e isso afeta o déficit"). A pessoa parte do
// primário do projeto de orçamento (ou da projeção da IFI), marca propostas e vê o resultado
// contra a meta, contra o piso da meta e contra o primário que faria a dívida parar de subir.
// Os efeitos vêm do builder (relatorios.PROPOSTAS_2027), com a fonte de cada um; os que são
// cálculo próprio dizem isso. Os efeitos somam como se um não mexesse no outro.
// Caio, 14/12/2026: "Tem que ter um gráfico e propostas ao longo do tempo pra ver quando
// equilibraria o déficit" e "Não precisa equilibrar o primário já em 2027, pode ser ao longo do
// tempo". Cada proposta traz o efeito ano a ano até 2035 (% do PIB) e o gráfico mostra o
// primário com as escolhas, o ano em que o déficit acaba e o ano em que a dívida para de subir.
// Caio, 14/12/2026: "Poderia colocar mais parâmetros e não números prontos? [...] Pra propostas
// que dê margem pra ajustar, ajuste. Link com oq temos também no site sobre os gastos". As
// propostas com `ajuste` ganham um botão de deslizar; fora do valor de quem estimou, o efeito é
// proporcional (cálculo próprio). Cada uma pode apontar a peça do site sobre o mesmo gasto.
// Caio, 14/12/2026: "No relatório final para o usuário mostra o resumo do que acontece com as
// escolhas dele para ele print e mostrar depois pra galera" e "Ordene do maior para o menor
// efeito, nao precisa mostrar todas as escolhas só as top x". O resumo no fim do simulador junta
// o ano do equilíbrio, o primário, a dívida e as principais escolhas, e vira imagem (PNG).
// Caio, 14/12/2026: "Mostre a estimativa da trajetória atual x com as escolhas pra comparar
// [...] acho que temos a trajetória esperada do focus, nao temos? Ou a nossa estimativa". A
// trajetória atual é a projeção da IFI (Governo Central, até 2035), que abre selecionada; o
// Focus pergunta o primário do setor público consolidado, não só o do Governo Central, por isso
// entra como referência no gráfico do primário e no da dívida, não como partida.
// Caio, 16/12/2026: "melhore um pouco a user interface para escolher as metas, e pode retirar as
// opções de gastos que vão aumentar ao invés de diminuir o déficit. Deixe uma sessão separada só
// para o simulador, e deixe mais intuitivo os textos, com explicações do que isso significa". O
// simulador ganhou página própria (Laboratório › Equilibre o primário), só tem propostas que
// melhoram o primário, explica cada uma e cada grupo em palavras simples, filtra por "mais
// imposto" ou "menos gasto" e mostra um placar fixo com o ano em que o déficit acaba.

import { numero, sinal } from "./formato";
import { botoesDaImagem, linhasDoTexto, montarGrafico, tema, type Desenho, type Figura } from "./grafico";
import { fonteComEnderecos } from "./fontes";
import { el } from "./pecas";
import { anoEmQueCai, ate, trajetoriaDaLDO } from "./simulador-ldo";
import type { EquilibrioDoPrimario, Grafico, PropostaDoPrimario, SimuladorLDO } from "./tipos";

declare const __ENDERECO__: string;

/** O resultado das escolhas, nas contas que o painel e a imagem mostram. */
export interface Conta {
  partida: number;
  soma: number;
  resultado: number;
  /** O resultado como a meta o mede: sem os precatórios que a lei deixa descontar. */
  paraMeta: number;
  /** O primário (no conceito do resultado) que cumpre a meta, o piso e o que estabiliza. */
  marcos: { meta: number; piso: number; estabiliza: number };
}

/** Os valores escolhidos nos botões de deslizar, por proposta. */
export type Valores = Map<string, number>;

/** O valor de um ajuste, escrito como a proposta pede ("corte de 50 %"). */
export function textoDoAjuste(formato: string, v: number): string {
  return formato.replace("{v}", numero(v, Number.isInteger(v) ? 0 : 1));
}

/** A proposta com o valor escolhido: efeito, série e faixa na proporção do ajuste, e o nome com
 *  o valor. Fora do valor de quem estimou, vira cálculo próprio. */
export function comValor(p: PropostaDoPrimario, valores: Valores): PropostaDoPrimario {
  const a = p.ajuste;
  if (!a) return p;
  const v = valores.get(p.id) ?? a.padrao;
  const f = (v - a.zero) / (a.padrao - a.zero);
  return {
    ...p,
    nome: `${p.nome} (${textoDoAjuste(a.formato, v)})`,
    efeito: p.efeito * f,
    faixa: p.faixa ? [p.faixa[0] * f, p.faixa[1] * f] : null,
    serie: p.serie.map((x) => x * f),
    propria: p.propria || v !== a.padrao,
  };
}

/** As propostas marcadas, cada uma com o valor escolhido. */
export function marcadasCom(
  eq: EquilibrioDoPrimario,
  escolhidas: Set<string>,
  valores: Valores = new Map(),
): PropostaDoPrimario[] {
  return eq.propostas.filter((p) => escolhidas.has(p.id)).map((p) => comValor(p, valores));
}

export function contaDoEquilibrio(
  eq: EquilibrioDoPrimario,
  partida: number,
  escolhidas: Set<string>,
  valores: Valores = new Map(),
): Conta {
  const marcadas = marcadasCom(eq, escolhidas, valores);
  const soma = marcadas.reduce((a, p) => a + p.efeito, 0);
  const resultado = partida + soma;
  return {
    partida,
    soma,
    resultado,
    paraMeta: resultado + eq.desconto_meta,
    marcos: {
      meta: eq.meta - eq.desconto_meta,
      piso: eq.meta_piso - eq.desconto_meta,
      estabiliza: (eq.estabiliza / 100) * eq.pib,
    },
  };
}

/** O primário ano a ano (% do PIB): a trajetória da partida mais a soma das escolhidas. */
export function primarioNoTempo(
  eq: EquilibrioDoPrimario,
  partida: number,
  escolhidas: Set<string>,
  valores: Valores = new Map(),
): number[] {
  const base = eq.partidas[partida]?.trajetoria ?? eq.anos.map(() => 0);
  const marcadas = marcadasCom(eq, escolhidas, valores);
  return eq.anos.map((_, i) => (base[i] ?? 0) + marcadas.reduce((a, p) => a + (p.serie[i] ?? 0), 0));
}

/** O ano a partir do qual o primário fica em zero ou acima até o fim; null se não fica.
 *  `passa` é o primeiro ano acima de zero, quando ele não se sustenta. */
export function anoDoEquilibrio(
  anos: number[],
  primario: number[],
): { desde: number | null; passa: number | null } {
  let desde: number | null = null;
  for (let i = anos.length - 1; i >= 0; i--) {
    if ((primario[i] ?? -1) < -0.0005) break;
    desde = anos[i] ?? null;
  }
  const i = primario.findIndex((v) => v >= -0.0005);
  return { desde, passa: desde === null && i >= 0 ? (anos[i] ?? null) : null };
}

/** A dívida com o primário escolhido: o simulador da LDO com o primário de cada ano trocado
 *  pela diferença entre a escolha e a trajetória do governo (mesmo juro e crescimento). */
export function dividaNoTempo(
  eq: EquilibrioDoPrimario,
  sim: SimuladorLDO,
  primario: number[],
): { anos: number[]; divida: number[]; cai: number | null } {
  const fim = Math.min(eq.anos[eq.anos.length - 1] ?? 2035, 2035);
  const s = ate(sim, fim);
  const governo = eq.partidas[0]?.trajetoria ?? [];
  const trocado: SimuladorLDO = {
    ...s,
    primario: s.anos.map((a, i) => {
      const j = eq.anos.indexOf(a);
      return (s.primario[i] ?? 0) + (j >= 0 ? (primario[j] ?? 0) - (governo[j] ?? 0) : 0);
    }),
  };
  const t = trajetoriaDaLDO(trocado, { crescimento: 0, juro: 0, primario: 0 });
  return { anos: s.anos, divida: t, cai: anoEmQueCai(s, t) };
}

/** Quantas escolhas o resumo lista; as outras saem somadas numa linha. */
export const NO_RESUMO = 5;

/** As escolhas do maior para o menor efeito em 2027, em módulo: as `n` primeiras e o resto. */
export function principais(
  marcadas: PropostaDoPrimario[],
  n = NO_RESUMO,
): { topo: PropostaDoPrimario[]; outras: number; resto: number } {
  const ordem = [...marcadas].sort((a, b) => Math.abs(b.efeito) - Math.abs(a.efeito));
  const fora = ordem.slice(n);
  return {
    topo: ordem.slice(0, n),
    outras: fora.length,
    resto: fora.reduce((s, p) => s + p.efeito, 0),
  };
}

/** A frase do ano em que o déficit acaba, curta, para o título do resumo. */
export function fraseDoEquilibrio(
  ano: number,
  ultimo: number,
  desde: number | null,
  passa: number | null,
): string {
  if (desde === ano) return `Sem déficit de ${ano} a ${ultimo}`;
  if (desde !== null) return `O déficit acaba em ${desde}`;
  if (passa !== null) return `O déficit some em ${passa}, mas volta antes de ${ultimo}`;
  return `O déficit não acaba até ${ultimo}`;
}

/** O que o resumo mostra: na tela e na imagem, os mesmos números. */
interface Resumo {
  titulo: string;
  partida: string;
  /** O nome curto da trajetória atual ("projeção da IFI", "metas do governo"). */
  atual: string;
  anos: number[];
  com: number[];
  sem: number[];
  primeiro: number;
  /** O ano em que o déficit acaba, com e sem as escolhas. */
  acaba: string;
  acabaSem: string;
  divida: number;
  dividaSem: number;
  cai: number | null;
  caiSem: number | null;
  marcadas: PropostaDoPrimario[];
}

/** O nome da trajetória atual para a partida escolhida. */
export function nomeDaTrajetoria(rotuloPartida: string): string {
  return rotuloPartida === "IFI" ? "projeção da IFI" : "metas do governo";
}

/** O ano em que o déficit acaba, em poucas palavras, para a tabela do resumo. */
export function acabaEm(ano: number, ultimo: number, desde: number | null, passa: number | null): string {
  if (desde === ano) return `não há déficit`;
  if (desde !== null) return `em ${desde}`;
  if (passa !== null) return `some em ${passa} e volta`;
  return `não acaba até ${ultimo}`;
}

const pct = (eq: EquilibrioDoPrimario, bi: number): string => {
  const v = (bi / eq.pib) * 100;
  return Math.abs(v) < 0.005 && v !== 0 ? "menos de 0,01 %" : `${numero(v, 2)} %`;
};
const bi = (v: number): string => `R$ ${numero(v, 1)} bi`;
const biSinal = (v: number): string => `${sinal(v, 1).replace(/^([+−])/, "$1R$ ")} bi`;

/** A escala da régua: do menor ao maior entre o zero, os marcos e o resultado, com folga. */
function escala(c: Conta): { min: number; max: number } {
  const valores = [0, c.partida, c.resultado, c.marcos.piso, c.marcos.meta, c.marcos.estabiliza];
  const min = Math.floor((Math.min(...valores) - 20) / 50) * 50;
  const max = Math.ceil((Math.max(...valores) + 20) / 50) * 50;
  return { min, max };
}

interface Marco {
  valor: number;
  rotulo: string;
  classe: string;
}

function marcosDa(c: Conta): Marco[] {
  return [
    { valor: c.marcos.piso, rotulo: "piso da meta, com o desconto", classe: "piso" },
    { valor: c.marcos.meta, rotulo: "meta, com o desconto", classe: "meta" },
    { valor: c.marcos.estabiliza, rotulo: "dívida para de subir", classe: "estabiliza" },
  ];
}

/** A régua na tela: o zero, a partida, os marcos e a barra do resultado. */
function regua(c: Conta): HTMLElement {
  const { min, max } = escala(c);
  const x = (v: number): string => `${((v - min) / (max - min)) * 100}%`;
  const caixa = el("div", "equilibrio-regua");
  const trilho = el("div", "equilibrio-trilho");
  const zero = el("i", "equilibrio-zero");
  zero.style.left = x(0);
  const barra = el("span", `equilibrio-barra ${c.resultado < 0 ? "negativo" : "positivo"}`);
  barra.style.left = x(Math.min(0, c.resultado));
  barra.style.width = `${(Math.abs(c.resultado) / (max - min)) * 100}%`;
  const partida = el("span", "equilibrio-partida");
  partida.style.left = x(c.partida);
  partida.title = `Partida: ${bi(c.partida)}`;
  trilho.append(barra, zero, partida);
  for (const m of marcosDa(c)) {
    const traco = el("i", `equilibrio-marco ${m.classe}`);
    traco.style.left = x(m.valor);
    traco.title = `${m.rotulo}: ${bi(m.valor)}`;
    trilho.append(traco);
  }
  const legenda = el("div", "equilibrio-legenda");
  for (const m of marcosDa(c)) {
    const item = el("span", m.classe);
    item.append(el("i"), document.createTextNode(`${m.rotulo} (${bi(m.valor)})`));
    legenda.append(item);
  }
  const p = el("span", "partida");
  p.append(el("i"), document.createTextNode(`partida (${bi(c.partida)})`));
  legenda.append(p);
  const eixo = el("div", "equilibrio-eixo");
  eixo.append(el("span", "", bi(min)), el("span", "", bi(max)));
  caixa.append(trilho, eixo, legenda);
  return caixa;
}

/** A mesma régua e a lista do que foi escolhido, no canvas, para a imagem. */
function desenho(eq: EquilibrioDoPrimario, c: Conta, marcadas: PropostaDoPrimario[]): Desenho {
  const css = getComputedStyle(document.documentElement);
  const v = (nome: string): string => css.getPropertyValue(nome).trim();
  const familia = getComputedStyle(document.body).fontFamily;
  const largura = 640;
  const alturaLinha = 20;
  const topoLista = 92;
  const linhas = marcadas.length ? marcadas.length + 1 : 1;
  const h = topoLista + linhas * alturaLinha;
  const { min, max } = escala(c);
  return {
    w: largura,
    h,
    pintar: (ctx, x0, y0) => {
      const xDe = (valor: number): number => x0 + ((valor - min) / (max - min)) * largura;
      const trilhoY = y0 + 14;
      // A barra do resultado, do zero até ele.
      ctx.fillStyle = c.resultado < 0 ? v("--vermelho") : v("--verde");
      const a = xDe(Math.min(0, c.resultado));
      ctx.fillRect(a, trilhoY, Math.abs(xDe(c.resultado) - xDe(0)), 16);
      // O zero.
      ctx.strokeStyle = v("--eixo");
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(xDe(0), trilhoY - 6);
      ctx.lineTo(xDe(0), trilhoY + 22);
      ctx.stroke();
      // Os marcos, com o nome embaixo.
      const cores: Record<string, string> = {
        piso: v("--tinta-3"),
        meta: v("--amarelo"),
        estabiliza: v("--azul"),
      };
      ctx.font = `400 11px ${familia}`;
      ctx.textBaseline = "top";
      const marcos = marcosDa(c);
      marcos.forEach((m, i) => {
        const xm = xDe(m.valor);
        ctx.strokeStyle = cores[m.classe] ?? v("--tinta-2");
        ctx.lineWidth = 2;
        ctx.setLineDash(m.classe === "piso" ? [3, 3] : []);
        ctx.beginPath();
        ctx.moveTo(xm, trilhoY - 8);
        ctx.lineTo(xm, trilhoY + 24);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = v("--tinta-2");
        const texto = `${m.rotulo} ${bi(m.valor)}`;
        const w = ctx.measureText(texto).width;
        ctx.textAlign = "left";
        const xt = Math.min(Math.max(x0, xm - w / 2), x0 + largura - w);
        ctx.fillText(texto, xt, trilhoY + 28 + (i % 2) * 14);
      });
      // A partida: um ponto vazado.
      ctx.beginPath();
      ctx.arc(xDe(c.partida), trilhoY + 8, 5, 0, 2 * Math.PI);
      ctx.fillStyle = v("--superficie");
      ctx.fill();
      ctx.strokeStyle = v("--tinta");
      ctx.lineWidth = 2;
      ctx.stroke();
      // A lista: a partida e cada proposta escolhida, com o efeito.
      let y = y0 + topoLista;
      ctx.textBaseline = "middle";
      const linha = (nome: string, valor: string, forte: boolean): void => {
        ctx.font = `${forte ? 500 : 400} 12px ${familia}`;
        ctx.fillStyle = v("--tinta");
        ctx.textAlign = "left";
        let n = nome;
        while (n.length > 3 && ctx.measureText(n).width > largura - 110) n = `${n.slice(0, -2)}…`;
        ctx.fillText(n, x0, y + alturaLinha / 2);
        ctx.textAlign = "right";
        ctx.fillText(valor, x0 + largura, y + alturaLinha / 2);
        y += alturaLinha;
      };
      if (!marcadas.length) {
        linha("Nenhuma proposta escolhida", "", false);
        return;
      }
      for (const p of marcadas) linha(`${p.nome}${p.propria ? " *" : ""}`, biSinal(p.efeito), false);
      linha(`Resultado em ${eq.ano}`, `${bi(c.resultado)} (${pct(eq, c.resultado)} do PIB)`, true);
    },
  };
}

/** O gráfico ao longo do tempo: o primário com as escolhas, sem elas e o que para a dívida
 *  (este, pelo anexo de metas do governo), com a linha do zero. */
function graficoNoTempo(
  eq: EquilibrioDoPrimario,
  rotuloPartida: string,
  com: number[],
  sem: number[],
  desde: number | null,
): Grafico {
  const pontos = (v: number[]): [string, number | null][] =>
    eq.anos.map((a, i) => [`${a}-01-01`, Math.round((v[i] ?? 0) * 100) / 100]);
  const ultimo = eq.anos[eq.anos.length - 1] ?? 2035;
  const focus = eq.focus_primario ?? [];
  const temFocus = focus.some((v) => v !== null && v !== undefined);
  return {
    id: "equilibrio-no-tempo",
    titulo:
      desde === null
        ? `Primário com as escolhas: o déficit não acaba até ${ultimo}`
        : desde === eq.ano
          ? `Primário com as escolhas: sem déficit de ${eq.ano} a ${ultimo}`
          : `Primário com as escolhas: o déficit acaba em ${desde}`,
    subtitulo: temFocus
      ? "Governo Central; o Focus é a mediana do mercado para o setor público consolidado"
      : "Governo Central",
    tipo: "linha",
    unidade: "% do PIB",
    casas: 2,
    periodicidade: "A",
    series: [
      { id: "com", nome: "Com as escolhas", papel: "realizado", tracejado_desde: null, pontos: pontos(com) },
      { id: "sem", nome: `Trajetória atual (${nomeDaTrajetoria(rotuloPartida)})`, papel: "previsao", tracejado_desde: null, pontos: pontos(sem) },
      ...(temFocus
        ? [
            {
              id: "focus",
              nome: "Focus (setor público)",
              papel: "consenso" as const,
              tracejado_desde: null,
              pontos: eq.anos.map((a, i): [string, number | null] => [`${a}-01-01`, focus[i] ?? null]),
            },
          ]
        : []),
      { id: "requerido", nome: "Para a dívida parar de subir (governo)", papel: "referencia", tracejado_desde: null, pontos: pontos(eq.requerido) },
    ],
    faixa: null,
    intervalos: [],
    linhas: [{ valor: 0, rotulo: "déficit zero" }],
    janela_anos: null,
    fonte: eq.fonte,
    nota: eq.nota,
    largura: "inteira",
  };
}

/** A dívida bruta com as escolhas contra a da trajetória atual e a que o Focus espera. */
function graficoDaDivida(
  sim: SimuladorLDO,
  rotuloPartida: string,
  anos: number[],
  com: number[],
  atual: number[],
): Grafico {
  const pontos = (v: number[]): [string, number | null][] =>
    anos.map((a, i) => [`${a}-01-01`, Math.round((v[i] ?? 0) * 10) / 10]);
  const focus = anos.map((a): [string, number | null] => {
    const j = sim.anos.indexOf(a);
    return [`${a}-01-01`, j >= 0 ? (sim.focus_divida[j] ?? null) : null];
  });
  const temFocus = focus.some(([, v]) => v !== null);
  return {
    id: "equilibrio-divida",
    titulo: "Dívida bruta: trajetória atual e com as escolhas",
    subtitulo: "Governo geral; com os juros e o crescimento do projeto da LDO",
    tipo: "linha",
    unidade: "% do PIB",
    casas: 1,
    periodicidade: "A",
    series: [
      { id: "com", nome: "Com as escolhas", papel: "realizado", tracejado_desde: null, pontos: pontos(com) },
      { id: "atual", nome: `Trajetória atual (${nomeDaTrajetoria(rotuloPartida)})`, papel: "previsao", tracejado_desde: null, pontos: pontos(atual) },
      ...(temFocus
        ? [{ id: "focus", nome: "Focus (mediana)", papel: "consenso" as const, tracejado_desde: null, pontos: focus }]
        : []),
    ],
    faixa: null,
    intervalos: [],
    linhas: [],
    janela_anos: null,
    fonte: sim.fonte,
    nota:
      "Cálculo próprio: a dívida do projeto da LDO com o primário de cada ano trocado pelo da trajetória." +
      (temFocus ? " O Focus é a mediana do mercado para a mesma dívida, nos anos que ele cobre." : ""),
    largura: "inteira",
  };
}

/** A tabela do resumo: a trajetória atual contra a com as escolhas, linha a linha. */
function comparacaoDoResumo(eq: EquilibrioDoPrimario, r: Resumo): [string, string, string][] {
  const ultimo = r.anos[r.anos.length - 1] ?? 2035;
  const u = r.anos.length - 1;
  const p = (v: number | undefined): string => `${sinal(v ?? 0, 2)} %`;
  const para = (cai: number | null): string => (cai !== null ? `em ${cai}` : `não para até ${ultimo}`);
  return [
    [`Primário em ${eq.ano}, % do PIB`, p(r.sem[0]), p(r.com[0])],
    [`Primário em ${ultimo}, % do PIB`, p(r.sem[u]), p(r.com[u])],
    ["O déficit acaba", r.acabaSem, r.acaba],
    [`Dívida bruta em ${ultimo}, % do PIB`, `${numero(r.dividaSem, 1)} %`, `${numero(r.divida, 1)} %`],
    ["A dívida para de subir", para(r.caiSem), para(r.cai)],
  ];
}

/** As linhas da lista do resumo: as principais escolhas e, se houver, o resto somado. */
function linhasDoResumo(r: Resumo): { nome: string; efeito: number; forte?: boolean }[] {
  if (!r.marcadas.length) return [];
  const { topo, outras, resto } = principais(r.marcadas);
  const linhas: { nome: string; efeito: number; forte?: boolean }[] = topo.map((p) => ({
    nome: `${p.nome}${p.propria ? "\u00a0*" : ""}`,
    efeito: p.efeito,
  }));
  if (outras) {
    linhas.push({ nome: outras === 1 ? "Mais 1 escolha" : `Mais ${outras} escolhas`, efeito: resto });
  }
  const soma = r.marcadas.reduce((s, p) => s + p.efeito, 0);
  linhas.push({ nome: "Soma das escolhas", efeito: soma, forte: true });
  return linhas;
}

/** A linha do primário com e sem as escolhas, pequena, em SVG (cores pelas variáveis do CSS). */
function linhaDoResumo(r: Resumo): SVGSVGElement {
  const ns = "http://www.w3.org/2000/svg";
  const w = 600;
  const h = 150;
  const m = { e: 34, d: 12, t: 10, b: 22 };
  const todos = [...r.com, ...r.sem, 0];
  const min = Math.min(...todos);
  const max = Math.max(...todos);
  const folga = (max - min || 1) * 0.12;
  const y = (v: number): number =>
    m.t + ((max + folga - v) / (max - min + 2 * folga)) * (h - m.t - m.b);
  const x = (i: number): number => m.e + (i / Math.max(1, r.anos.length - 1)) * (w - m.e - m.d);
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
  svg.setAttribute("class", "equilibrio-resumo-linha");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "Primário com e sem as escolhas, em % do PIB");
  const no = (tag: string, attrs: Record<string, string>, texto?: string): SVGElement => {
    const e = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
    if (texto) e.textContent = texto;
    svg.append(e);
    return e;
  };
  no("line", { x1: String(m.e), x2: String(w - m.d), y1: String(y(0)), y2: String(y(0)), class: "zero" });
  no("text", { x: String(m.e - 6), y: String(y(0) + 4), class: "eixo", "text-anchor": "end" }, "0 %");
  const caminho = (v: number[]): string => v.map((p, i) => `${i ? "L" : "M"}${x(i)},${y(p)}`).join("");
  no("path", { d: caminho(r.sem), class: "sem" });
  no("path", { d: caminho(r.com), class: "com" });
  const ultimo = r.anos.length - 1;
  no("circle", { cx: String(x(ultimo)), cy: String(y(r.com[ultimo] ?? 0)), r: "4", class: "ponto" });
  r.anos.forEach((a, i) => {
    if (i !== 0 && i !== ultimo && i % 2) return;
    const ancora = i === 0 ? "start" : i === ultimo ? "end" : "middle";
    const xi = i === 0 ? x(i) - 14 : i === ultimo ? x(i) + 10 : x(i);
    no("text", { x: String(xi), y: String(h - 4), class: "eixo", "text-anchor": ancora }, String(a));
  });
  return svg;
}

/** O resumo na tela: o cartão para a pessoa tirar print. */
function cartaoDoResumo(eq: EquilibrioDoPrimario, r: Resumo): HTMLElement {
  const cartao = el("div", "equilibrio-resumo-cartao");
  cartao.append(el("p", "equilibrio-resumo-chamada", "Meu plano para o primário"));
  cartao.append(el("h4", "equilibrio-resumo-titulo", r.titulo));
  const tabela = el("table", "equilibrio-resumo-tabela");
  const cabeca = el("tr");
  cabeca.append(el("th", ""), el("th", "", `Trajetória atual (${r.atual})`), el("th", "com", "Com as escolhas"));
  tabela.append(el("thead"));
  tabela.tHead?.append(cabeca);
  const corpo = el("tbody");
  for (const [rotulo, atual, com] of comparacaoDoResumo(eq, r)) {
    const tr = el("tr");
    tr.append(el("th", "", rotulo), el("td", "", atual), el("td", "com", com));
    corpo.append(tr);
  }
  tabela.append(corpo);
  cartao.append(tabela);
  const legenda = el("p", "equilibrio-resumo-legenda");
  legenda.append(el("span", "com", "Com as escolhas"), el("span", "sem", `Trajetória atual (${r.atual})`));
  cartao.append(legenda, linhaDoResumo(r));
  const linhas = linhasDoResumo(r);
  if (linhas.length) {
    cartao.append(el("p", "equilibrio-resumo-sub", `As principais escolhas, pelo efeito em ${eq.ano}`));
    const lista = el("ol", "equilibrio-resumo-lista");
    for (const l of linhas) {
      const li = el("li", l.forte ? "soma" : "");
      const valor = el("b", l.efeito < -0.005 ? "piora" : "melhora", biSinal(l.efeito));
      li.append(el("span", "", l.nome), valor);
      lista.append(li);
    }
    cartao.append(lista);
  } else {
    cartao.append(el("p", "equilibrio-resumo-sub", "Nenhuma proposta escolhida ainda."));
  }
  const pe = [`Partida: ${r.partida}`, `primário de ${eq.ano} com as escolhas: ${bi(r.primeiro)}`];
  if (r.marcadas.some((p) => p.propria)) pe.push("* cálculo próprio");
  cartao.append(
    el("p", "equilibrio-resumo-pe", `${pe.join(" · ")}.`),
    el("p", "equilibrio-resumo-marca", `sacibras · painel da economia brasileira · ${__ENDERECO__}`),
  );
  return cartao;
}

/** O mesmo resumo no canvas, para o PNG e o Copiar. */
function desenhoDoResumo(eq: EquilibrioDoPrimario, r: Resumo): Desenho {
  const css = getComputedStyle(document.documentElement);
  const v = (nome: string): string => css.getPropertyValue(nome).trim();
  const familia = getComputedStyle(document.body).fontFamily;
  const largura = 640;
  const linhasTabela = comparacaoDoResumo(eq, r);
  const altoLinhaTabela = 26;
  const altoNumeros = (linhasTabela.length + 1) * altoLinhaTabela + 4;
  const altoLinha = 150;
  const linhas = linhasDoResumo(r);
  const alturaItem = 24;
  const topoLista = altoNumeros + 14 + 20 + altoLinha + 16;
  const h = topoLista + (linhas.length ? 22 + linhas.length * alturaItem : 24);
  return {
    w: largura,
    h,
    pintar: (ctx, x0, y0) => {
      ctx.textBaseline = "top";
      // A tabela: a trajetória atual contra a com as escolhas.
      const xAtual = x0 + largura * 0.7;
      const xCom = x0 + largura - 10;
      ctx.fillStyle = v("--verde-claro");
      ctx.beginPath();
      ctx.roundRect(x0 + largura * 0.73, y0, largura * 0.27, altoNumeros, 8);
      ctx.fill();
      const meio = (i: number): number => y0 + i * altoLinhaTabela + altoLinhaTabela / 2 + 2;
      ctx.textBaseline = "middle";
      ctx.font = `500 11.5px ${familia}`;
      ctx.fillStyle = v("--tinta-2");
      ctx.textAlign = "right";
      ctx.fillText(`Trajetória atual (${r.atual})`, xAtual, meio(0));
      ctx.fillStyle = v("--tinta");
      ctx.fillText("Com as escolhas", xCom, meio(0));
      linhasTabela.forEach(([rotulo, atual, com], i) => {
        const yl = meio(i + 1);
        ctx.strokeStyle = v("--fio");
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(x0, y0 + (i + 1) * altoLinhaTabela + 2);
        ctx.lineTo(x0 + largura * 0.73, y0 + (i + 1) * altoLinhaTabela + 2);
        ctx.stroke();
        ctx.textAlign = "left";
        ctx.fillStyle = v("--tinta-2");
        ctx.font = `400 12.5px ${familia}`;
        ctx.fillText(rotulo, x0, yl);
        ctx.textAlign = "right";
        ctx.fillText(atual, xAtual, yl);
        ctx.fillStyle = v("--tinta");
        ctx.font = `600 13.5px ${familia}`;
        ctx.fillText(com, xCom, yl);
      });
      ctx.textBaseline = "top";
      ctx.textAlign = "left";
      // A legenda e a linha.
      let y = y0 + altoNumeros + 14;
      ctx.font = `400 12px ${familia}`;
      ctx.lineWidth = 3;
      ctx.strokeStyle = v("--verde");
      ctx.beginPath();
      ctx.moveTo(x0, y + 7);
      ctx.lineTo(x0 + 16, y + 7);
      ctx.stroke();
      ctx.fillStyle = v("--tinta-2");
      ctx.fillText("Com as escolhas", x0 + 22, y);
      const xs = x0 + 22 + ctx.measureText("Com as escolhas").width + 18;
      ctx.lineWidth = 2;
      ctx.strokeStyle = v("--tinta-3");
      ctx.setLineDash([5, 4]);
      ctx.beginPath();
      ctx.moveTo(xs, y + 7);
      ctx.lineTo(xs + 16, y + 7);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillText(`Trajetória atual (${r.atual})`, xs + 22, y);
      y += 20;
      const todos = [...r.com, ...r.sem, 0];
      const min = Math.min(...todos);
      const max = Math.max(...todos);
      const folga = (max - min || 1) * 0.12;
      const e = 34;
      const yDe = (p: number): number =>
        y + 6 + ((max + folga - p) / (max - min + 2 * folga)) * (altoLinha - 28);
      const xDe = (i: number): number =>
        x0 + e + (i / Math.max(1, r.anos.length - 1)) * (largura - e - 10);
      ctx.strokeStyle = v("--eixo");
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(x0 + e, yDe(0));
      ctx.lineTo(x0 + largura - 10, yDe(0));
      ctx.stroke();
      ctx.fillStyle = v("--tinta-3");
      ctx.font = `400 11px ${familia}`;
      ctx.textAlign = "right";
      ctx.textBaseline = "middle";
      ctx.fillText("0 %", x0 + e - 6, yDe(0));
      const tracar = (s: number[], cor: string, larg: number, tracejado: boolean): void => {
        ctx.strokeStyle = cor;
        ctx.lineWidth = larg;
        ctx.setLineDash(tracejado ? [5, 4] : []);
        ctx.beginPath();
        s.forEach((p, i) => (i ? ctx.lineTo(xDe(i), yDe(p)) : ctx.moveTo(xDe(i), yDe(p))));
        ctx.stroke();
        ctx.setLineDash([]);
      };
      tracar(r.sem, v("--tinta-3"), 2, true);
      tracar(r.com, v("--verde"), 3, false);
      const u = r.anos.length - 1;
      ctx.fillStyle = v("--verde");
      ctx.beginPath();
      ctx.arc(xDe(u), yDe(r.com[u] ?? 0), 4, 0, 2 * Math.PI);
      ctx.fill();
      ctx.fillStyle = v("--tinta-3");
      ctx.textAlign = "center";
      ctx.textBaseline = "top";
      r.anos.forEach((a, i) => {
        if (i !== 0 && i !== u && i % 2) return;
        ctx.fillText(String(a), xDe(i), y + altoLinha - 16);
      });
      // A lista das principais escolhas.
      y = y0 + topoLista;
      ctx.textAlign = "left";
      ctx.fillStyle = v("--tinta-2");
      ctx.font = `500 12px ${familia}`;
      if (!linhas.length) {
        ctx.fillText("Nenhuma proposta escolhida ainda.", x0, y);
        return;
      }
      ctx.fillText(`As principais escolhas, pelo efeito em ${eq.ano}`, x0, y);
      y += 22;
      ctx.textBaseline = "middle";
      for (const l of linhas) {
        if (l.forte) {
          ctx.strokeStyle = v("--fio");
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(x0, y);
          ctx.lineTo(x0 + largura, y);
          ctx.stroke();
        }
        ctx.font = `${l.forte ? 600 : 400} 13px ${familia}`;
        ctx.fillStyle = v("--tinta");
        ctx.textAlign = "left";
        let n = l.nome;
        while (n.length > 3 && ctx.measureText(n).width > largura - 120) n = `${n.slice(0, -2)}…`;
        ctx.fillText(n, x0, y + alturaItem / 2);
        ctx.textAlign = "right";
        ctx.fillStyle = l.efeito < -0.005 ? v("--vermelho") : v("--verde");
        ctx.font = `600 13px ${familia}`;
        ctx.fillText(biSinal(l.efeito), x0 + largura, y + alturaItem / 2);
        y += alturaItem;
      }
    },
  };
}

export function montarEquilibrio(eq: EquilibrioDoPrimario, sim: SimuladorLDO): HTMLElement[] {
  const painel = el("div", "simulador equilibrio");
  const escolhidas = new Set<string>();
  const valores: Valores = new Map();
  // Abre na projeção da IFI, a estimativa da trajetória atual; o projeto do governo é meta.
  let indicePartida = Math.max(0, eq.partidas.findIndex((p) => p.rotulo === "IFI"));
  let partida = eq.partidas[indicePartida]?.valor ?? 0;
  let rotuloPartida = eq.partidas[indicePartida]?.rotulo ?? "";
  const ultimoAno = eq.anos[eq.anos.length - 1] ?? 2035;
  const ifi = eq.partidas.find((p) => p.rotulo === "IFI");

  // O que é isto, em palavras simples, antes de qualquer número.
  const intro = el("div", "equilibrio-intro");
  const paragrafo = (rotulo: string, texto: string): HTMLElement => {
    const p = el("p");
    p.append(el("b", "", rotulo), document.createTextNode(` ${texto}`));
    return p;
  };
  intro.append(
    paragrafo(
      "O que é o primário.",
      "É o que o governo arrecada menos o que ele gasta, sem contar os juros da dívida. " +
        "Quando gasta mais do que arrecada, o primário fica negativo: é o déficit. Para cobrir " +
        "a diferença, o governo pega dinheiro emprestado, e a dívida cresce.",
    ),
    paragrafo(
      "O que você faz aqui.",
      (ifi
        ? `Pela projeção da IFI, o órgão do Senado que acompanha as contas públicas, o governo ` +
          `fecha ${eq.ano} com ${ifi.valor < 0 ? "déficit" : "saldo"} de ${bi(Math.abs(ifi.valor))}. `
        : "") +
        "Escolha cortes de gastos e aumentos de impostos que estão em debate e veja em que ano " +
        "o déficit acaba e o que acontece com a dívida.",
    ),
  );

  // Passo 1: de onde parte, o projeto do governo ou a projeção da IFI.
  const titulo1 = el("h4", "equilibrio-passo", "1. De onde partir");
  const linhaPartida = el("label", "controle equilibrio-partida-escolha");
  const rotulo = el("span", "controle-rotulo", "As contas sem nenhuma proposta");
  rotulo.append(el("small", "", `primário do Governo Central em ${eq.ano}`));
  const lista = el("select", "escolha");
  lista.id = "equilibrio-partida";
  eq.partidas.forEach((p, i) => {
    const nome = p.rotulo === "IFI" ? "Trajetória atual, pela IFI" : p.rotulo;
    const o = el("option", "", `${nome}: ${bi(p.valor)} em ${eq.ano}`);
    o.value = String(i);
    lista.append(o);
  });
  lista.value = String(indicePartida);
  const explicaPartida = el("p", "equilibrio-explica");
  const pintarPartida = (): void => {
    explicaPartida.textContent = eq.partidas[indicePartida]?.explica ?? "";
    explicaPartida.hidden = !explicaPartida.textContent;
  };
  pintarPartida();
  lista.addEventListener("change", () => {
    const p = eq.partidas[Number(lista.value)];
    if (!p) return;
    partida = p.valor;
    indicePartida = Number(lista.value);
    rotuloPartida = p.rotulo;
    pintarPartida();
    pintar();
  });
  linhaPartida.append(rotulo, lista);

  // Passo 2: as propostas. Todas melhoram o primário (Caio, 16/12/2026).
  const titulo2 = el("h4", "equilibrio-passo", "2. Escolha as propostas");
  const explicaPropostas = el(
    "p",
    "equilibrio-explica",
    `Todas melhoram as contas: fazem entrar mais imposto ou sair menos gasto. O número verde é ` +
      `quanto cada uma rende em ${eq.ano}, em reais e em % do PIB, o tamanho da economia. ` +
      "As que têm um botão de deslizar deixam você escolher o tamanho do corte.",
  );

  // Filtro (todas, mais imposto, menos gasto) e atalhos.
  const barra = el("div", "equilibrio-barra-de-escolha");
  const filtro = el("div", "equilibrio-filtro");
  filtro.setAttribute("role", "group");
  filtro.setAttribute("aria-label", "Mostrar");
  type Filtro = "todas" | "receita" | "gasto";
  let filtrando: Filtro = "todas";
  const botoesDoFiltro = new Map<Filtro, HTMLButtonElement>();
  const itens: { lado: string; item: HTMLElement; bloco: HTMLElement }[] = [];
  const aplicarFiltro = (): void => {
    for (const [f, b] of botoesDoFiltro) b.setAttribute("aria-pressed", String(f === filtrando));
    for (const x of itens) x.item.hidden = filtrando !== "todas" && x.lado !== filtrando;
    for (const bloco of new Set(itens.map((x) => x.bloco))) {
      bloco.hidden = itens.every((x) => x.bloco !== bloco || x.item.hidden);
    }
  };
  for (const [f, nome] of [
    ["todas", "Todas"],
    ["receita", "Mais imposto"],
    ["gasto", "Menos gasto"],
  ] as const) {
    const b = el("button", "botao", nome);
    b.type = "button";
    b.addEventListener("click", () => {
      filtrando = f;
      aplicarFiltro();
    });
    botoesDoFiltro.set(f, b);
    filtro.append(b);
  }
  const atalhos = el("div", "cenarios");
  const caixas = new Map<string, HTMLInputElement>();
  const voltarAjustes: (() => void)[] = [];
  const marcarSo = (ids: string[]): void => {
    escolhidas.clear();
    valores.clear();
    voltarAjustes.forEach((f) => f());
    ids.forEach((id) => escolhidas.add(id));
    for (const [id, c] of caixas) c.checked = escolhidas.has(id);
    pintar();
  };
  const doPacote = eq.propostas
    .filter((p) => p.grupo.startsWith("Pacote do governo"))
    .map((p) => p.id);
  const pacote = el("button", "botao", "Marcar o pacote do governo");
  pacote.type = "button";
  pacote.addEventListener("click", () => marcarSo(doPacote));
  const limpar = el("button", "botao", "Desmarcar tudo");
  limpar.type = "button";
  limpar.addEventListener("click", () => marcarSo([]));
  atalhos.append(pacote, limpar);
  barra.append(filtro, atalhos);

  // As propostas, por grupo, cada grupo com o que ele é.
  const grupos = el("div", "equilibrio-grupos");
  const nomesDosGrupos = eq.grupos?.length
    ? eq.grupos.map((g) => g.nome)
    : [...new Set(eq.propostas.map((p) => p.grupo))];
  for (const g of nomesDosGrupos) {
    const daqui = eq.propostas.filter((x) => x.grupo === g);
    if (!daqui.length) continue;
    const bloco = el("fieldset", "equilibrio-grupo");
    bloco.append(el("legend", "", g));
    const sobre = eq.grupos?.find((x) => x.nome === g)?.explica;
    if (sobre) bloco.append(el("p", "equilibrio-grupo-explica", sobre));
    for (const p of daqui) {
      const item = el("div", "equilibrio-item");
      const lado = p.lado ?? "gasto";
      item.dataset.lado = lado;
      itens.push({ lado, item, bloco });
      const linha = el("label", "marcar equilibrio-proposta");
      const caixa = el("input");
      caixa.type = "checkbox";
      caixa.value = p.id;
      caixas.set(p.id, caixa);
      caixa.addEventListener("change", () => {
        if (caixa.checked) escolhidas.add(p.id);
        else escolhidas.delete(p.id);
        pintar();
      });
      const texto = el("span", "equilibrio-texto");
      const cabeca = el("span", "equilibrio-nome");
      const efeito = el("b");
      const fatia = el("span", "equilibrio-fatia");
      const pintarEfeito = (): void => {
        const e = comValor(p, valores).efeito;
        efeito.className = e < -0.005 ? "piora" : "melhora";
        efeito.textContent = biSinal(e);
        fatia.textContent = `${pct(eq, e)} do PIB`;
      };
      pintarEfeito();
      cabeca.append(el("span", "", p.nome), efeito);
      const etiquetas = el("span", "equilibrio-etiquetas");
      etiquetas.append(
        el("span", `etiqueta ${lado}`, lado === "receita" ? "Mais imposto" : "Menos gasto"),
        el("span", "etiqueta", (p.quando.split(";")[0] ?? "").trim() || "todo ano"),
        fatia,
      );
      texto.append(cabeca, etiquetas);
      if (p.explica) texto.append(el("span", "equilibrio-o-que-e", p.explica));
      linha.append(caixa, texto);
      item.append(linha);
      const a = p.ajuste;
      if (a) {
        // O botão de deslizar fica fora do rótulo: mexer nele marca a proposta.
        const ajuste = el("div", "equilibrio-ajuste");
        const entrada = el("input");
        entrada.type = "range";
        entrada.id = `equilibrio-${p.id}`;
        entrada.min = String(a.minimo);
        entrada.max = String(a.maximo);
        entrada.step = String(a.passo);
        entrada.value = String(a.padrao);
        entrada.setAttribute("aria-label", `${a.rotulo}: ${p.nome}`);
        const valor = el("output", "controle-valor", textoDoAjuste(a.formato, a.padrao));
        valor.htmlFor.add(entrada.id);
        entrada.addEventListener("input", () => {
          const v = Number(entrada.value);
          valores.set(p.id, v);
          valor.textContent = textoDoAjuste(a.formato, v);
          pintarEfeito();
          if (!escolhidas.has(p.id)) {
            escolhidas.add(p.id);
            caixa.checked = true;
          }
          pintar();
        });
        voltarAjustes.push(() => {
          entrada.value = String(a.padrao);
          valor.textContent = textoDoAjuste(a.formato, a.padrao);
          pintarEfeito();
        });
        ajuste.append(entrada, valor);
        item.append(ajuste);
      }
      // De onde vem o número: a conta, a faixa de quem estimou, a fonte e a peça do site.
      const origem = el("details", "equilibrio-origem");
      origem.append(el("summary", "", "De onde vem o número"));
      const detalhe = [p.quando, p.propria ? "cálculo próprio" : ""].filter(Boolean);
      if (p.ajuste && !p.propria) detalhe.push("outro valor: cálculo próprio");
      origem.append(
        el("p", "", p.conta + (detalhe.length ? ` (${detalhe.join("; ")})` : "")),
        el("p", "equilibrio-fonte", `Fonte: ${p.fonte}`),
      );
      if (p.ver) {
        const ver = el("a", "equilibrio-ver", `Veja no site: ${p.ver.titulo}`);
        ver.href = p.ver.endereco;
        origem.append(ver);
      }
      item.append(origem);
      bloco.append(item);
    }
    grupos.append(bloco);
  }
  aplicarFiltro();

  // O placar, preso embaixo da tela enquanto a pessoa escolhe: quantas, quanto e quando.
  const placar = el("div", "equilibrio-placar");
  placar.setAttribute("aria-live", "polite");
  const placarQuantas = el("span", "equilibrio-placar-item");
  const placarSoma = el("span", "equilibrio-placar-item");
  const placarQuando = el("span", "equilibrio-placar-item equilibrio-placar-quando");
  const irAoResultado = el("a", "equilibrio-placar-ir", "Ver o resultado ↓");
  irAoResultado.href = "#equilibrio-resultado";
  irAoResultado.addEventListener("click", (e) => {
    e.preventDefault();
    document.getElementById("equilibrio-resultado")?.scrollIntoView({ behavior: "smooth" });
  });
  placar.append(placarQuantas, placarSoma, placarQuando, irAoResultado);

  const resultado = el("p", "posicao");
  const meta = el("p", "posicao");
  const estabiliza = el("p", "posicao");
  const divida = el("p", "posicao");
  const tela = el("div");

  // Passo 3, ao longo do tempo: o primário ano a ano, o ano do equilíbrio e a dívida.
  const tituloTempo = el("h4", "equilibrio-passo", "3. O que acontece");
  tituloTempo.id = "equilibrio-resultado";
  const explicaTempo = el(
    "p",
    "equilibrio-explica",
    `De ${eq.ano} a ${ultimoAno}, ano a ano. No primeiro gráfico, acima de zero o governo ` +
      "arrecada mais do que gasta; abaixo, tem déficit. O segundo mostra a dívida bruta, em % " +
      "do PIB: quando a linha para de subir, a dívida deixou de crescer mais que a economia. Nos " +
      "dois, compare a linha das suas escolhas com a trajetória atual, sem elas.",
  );
  const titulo2027 = el("h4", "equilibrio-subtitulo", `A meta de ${eq.ano}`);
  const explica2027 = el(
    "p",
    "equilibrio-explica",
    `A LDO, a lei que orienta o orçamento, fixa uma meta para o primário de cada ano. A de ` +
      `${eq.ano} é de ${bi(eq.meta)}, com uma margem de tolerância: acima de ${bi(eq.meta_piso)}, ` +
      `a meta já conta como cumprida. Na conta da meta, o governo pode deixar de fora ` +
      `${bi(eq.desconto_meta)}, a maior parte em precatórios, dívidas que a Justiça manda pagar. ` +
      "A régua mostra onde as suas escolhas deixam o ano.",
  );
  const tempo = el("p", "posicao");
  const telaTempo = el("div", "equilibrio-tempo");
  const telaDivida = el("div", "equilibrio-tempo");

  // O resumo no fim, para print: o mesmo que a imagem do "PNG" ao lado dele.
  const tituloResumo = el("h4", "equilibrio-subtitulo", "Resumo para compartilhar");
  const explicaResumo = el(
    "p",
    "equilibrio-explica",
    "Um cartão com o que as suas escolhas fazem. Compartilhe a imagem e o link para outras " +
      "pessoas fazerem o plano delas, ou baixe a imagem em pé, no formato do celular.",
  );
  const telaResumo = el("div", "equilibrio-resumo");
  let resumo: Resumo | null = null;

  let ultima: Conta = contaDoEquilibrio(eq, partida, escolhidas, valores);
  function pintar(): void {
    const c = contaDoEquilibrio(eq, partida, escolhidas, valores);
    ultima = c;
    resultado.replaceChildren(
      document.createTextNode(`Primário de ${eq.ano} com as suas escolhas: `),
      el("b", "", `${bi(c.resultado)} (${pct(eq, c.resultado)} do PIB)`),
      document.createTextNode(
        escolhidas.size ? `, ${biSinal(c.soma)} sobre a partida.` : ". Marque propostas acima.",
      ),
    );
    const faltaMeta = eq.meta - c.paraMeta;
    const faltaPiso = eq.meta_piso - c.paraMeta;
    meta.replaceChildren(
      document.createTextNode(
        `Meta de ${bi(eq.meta)}, que desconta ${bi(eq.desconto_meta)} de precatórios: `,
      ),
      el(
        "b",
        "",
        faltaMeta <= 0
          ? "cumpre"
          : faltaPiso <= 0
            ? `cumpre só pelo piso (faltam ${bi(faltaMeta)} para o centro)`
            : `não cumpre (faltam ${bi(faltaPiso)} para o piso)`,
      ),
      document.createTextNode("."),
    );
    const faltaEstabiliza = c.marcos.estabiliza - c.resultado;
    estabiliza.replaceChildren(
      document.createTextNode(
        `Para a dívida parar de crescer mais que a economia já em ${eq.ano}, o primário teria de ser ${numero(eq.estabiliza, 1)} % do PIB (${bi(c.marcos.estabiliza)}): `,
      ),
      el("b", "", faltaEstabiliza <= 0 ? "alcança" : `faltam ${bi(faltaEstabiliza)}`),
      document.createTextNode("."),
    );
    const noTempo = primarioNoTempo(eq, indicePartida, escolhidas, valores);
    const semPropostas = eq.partidas[indicePartida]?.trajetoria ?? [];
    const { desde, passa } = anoDoEquilibrio(eq.anos, noTempo);
    const fimDoPrimario = noTempo[noTempo.length - 1] ?? 0;
    tempo.replaceChildren(
      document.createTextNode("Ao longo do tempo, o déficit "),
      el(
        "b",
        "",
        desde === eq.ano
          ? `não aparece: o primário fica acima de zero de ${eq.ano} a ${ultimoAno}`
          : desde !== null
            ? `acaba em ${desde}`
            : passa !== null
              ? `some em ${passa}, mas volta antes de ${ultimoAno}`
              : `não acaba até ${ultimoAno}`,
      ),
      document.createTextNode(
        ` (em ${ultimoAno}, ${sinal(fimDoPrimario, 2)} % do PIB, contra ${sinal(semPropostas[semPropostas.length - 1] ?? 0, 2)} % sem as propostas).`,
      ),
    );
    const d = dividaNoTempo(eq, sim, noTempo);
    const atual = dividaNoTempo(eq, sim, semPropostas);
    const dividaSem = atual.divida[atual.divida.length - 1] ?? sim.divida_inicial;
    const fimDaDivida = d.divida[d.divida.length - 1] ?? dividaSem;
    const semFim = anoDoEquilibrio(eq.anos, semPropostas);
    divida.hidden = false;
    divida.replaceChildren(
      document.createTextNode("A dívida bruta "),
      el("b", "", d.cai !== null ? `para de subir em ${d.cai}` : `não para de subir até ${ultimoAno}`),
      document.createTextNode(
        ` e chega a ${numero(fimDaDivida, 1)} % do PIB em ${ultimoAno} (${numero(dividaSem, 1)} % na trajetória atual, ${nomeDaTrajetoria(rotuloPartida)}), com os juros e o crescimento do projeto da LDO.`,
      ),
    );
    telaTempo.replaceChildren(montarGrafico(graficoNoTempo(eq, rotuloPartida, noTempo, semPropostas, desde)));
    telaDivida.replaceChildren(montarGrafico(graficoDaDivida(sim, rotuloPartida, d.anos, d.divida, atual.divida)));
    tela.replaceChildren(regua(c));
    resumo = {
      titulo: fraseDoEquilibrio(eq.ano, ultimoAno, desde, passa),
      partida: `${rotuloPartida} (${bi(c.partida)} em ${eq.ano})`,
      anos: eq.anos,
      com: noTempo,
      sem: semPropostas,
      atual: nomeDaTrajetoria(rotuloPartida),
      primeiro: c.resultado,
      acaba: acabaEm(eq.ano, ultimoAno, desde, passa),
      acabaSem: acabaEm(eq.ano, ultimoAno, semFim.desde, semFim.passa),
      divida: fimDaDivida,
      dividaSem,
      cai: d.cai,
      caiSem: atual.cai,
      marcadas: marcadasCom(eq, escolhidas, valores),
    };
    telaResumo.replaceChildren(cartaoDoResumo(eq, resumo));
    // O placar: o mesmo, curto, preso embaixo da tela.
    const n = escolhidas.size;
    placarQuantas.replaceChildren(
      el("small", "", "Escolhidas"),
      el("b", "", n ? `${n} ${n === 1 ? "proposta" : "propostas"}` : "nenhuma"),
    );
    placarSoma.replaceChildren(
      el("small", "", `Rendem em ${eq.ano}`),
      el("b", n ? "melhora" : "", n ? biSinal(c.soma) : "R$ 0"),
    );
    placarQuando.replaceChildren(
      el("small", "", "O déficit"),
      el(
        "b",
        desde !== null ? "melhora" : "",
        desde === eq.ano
          ? `some já em ${eq.ano}`
          : desde !== null
            ? `acaba em ${desde}`
            : acabaEm(eq.ano, ultimoAno, desde, passa),
      ),
    );
  }
  pintar();

  const marcadas = (): PropostaDoPrimario[] => marcadasCom(eq, escolhidas, valores);
  const fonte = `Fonte: ${eq.fonte}`;
  const pe = el("footer", "grafico-pe");
  const acoes = el("span", "acoes");
  acoes.append(
    ...botoesDaImagem(
      (): Figura => ({
        id: "equilibrio-primario",
        titulo: `Primário de ${eq.ano}: ${bi(ultima.resultado)} (${pct(eq, ultima.resultado)} do PIB)`,
        sub: `Partida: ${rotuloPartida} (${bi(ultima.partida)}); ${marcadas().length} propostas escolhidas`,
        fonte: fonteComEnderecos(fonte),
        nota: marcadas().some((p) => p.propria) ? "* cálculo próprio. " + eq.nota : eq.nota,
        legenda: [],
        desenho: desenho(eq, ultima, marcadas()),
      }),
    ),
  );
  pe.append(el("span", "fonte", fonte), acoes);

  const peResumo = el("footer", "grafico-pe equilibrio-resumo-acoes");
  const acoesResumo = el("span", "acoes");
  acoesResumo.append(
    ...botoesDeCompartilhar(() => (resumo ? { eq, r: resumo } : null)),
    ...botoesDaImagem((): Figura | null =>
      resumo
        ? {
            id: "meu-plano-do-primario",
            titulo: resumo.titulo,
            sub: `Meu plano para o primário do Governo Central, de ${eq.ano} a ${ultimoAno}`,
            // A lista inteira das fontes fica no site; a imagem diz de onde vêm, em poucas palavras.
            fonte:
              "Fonte: a de cada proposta no simulador (IFI, Consultoria de Orçamentos do Senado, " +
              `PLOA e PLDO ${eq.ano}, imprensa) e cálculo próprio.`,
            nota:
              (resumo.marcadas.some((p) => p.propria) ? "* cálculo próprio. " : "") +
              `Partida: ${resumo.partida}. Efeitos somados sem interação; a dívida usa os juros e o crescimento do projeto da LDO.`,
            legenda: [],
            desenho: desenhoDoResumo(eq, resumo),
          }
        : null,
    ),
  );
  peResumo.append(
    el("span", "fonte", "Mande a imagem e o link do simulador, ou baixe a imagem"),
    acoesResumo,
  );

  painel.append(
    titulo1,
    linhaPartida,
    explicaPartida,
    titulo2,
    explicaPropostas,
    barra,
    grupos,
    placar,
  );
  return [
    intro,
    painel,
    tituloTempo,
    explicaTempo,
    tempo,
    divida,
    telaTempo,
    telaDivida,
    titulo2027,
    explica2027,
    resultado,
    meta,
    estabiliza,
    tela,
    pe,
    tituloResumo,
    explicaResumo,
    telaResumo,
    peResumo,
  ];
}

// Caio, 16/12/2026: "Imagem de celular, se tiver um botão lá pra compartilhar o resumo das
// escolhas melhor ainda". O resumo também sai em pé, no formato da tela do celular (1080 × 1920),
// com o convite e o endereço do simulador, e o botão "Compartilhar" manda a imagem e o link pelo
// menu do próprio celular; onde o navegador não sabe compartilhar, ele copia o link.

/** A largura e a altura da imagem em pé, antes de dobrar (1080 × 1920 no arquivo). */
const CELULAR = { w: 540, h: 960 };

/** O endereço do simulador, para o link que vai junto. */
function enderecoDoSimulador(): string {
  return `${location.origin}${location.pathname}#laboratorio/equilibrio`;
}

/** O resumo em pé, para o celular: o título grande, os dois números que mais contam, a linha
 *  do primário, as principais escolhas e o convite com o endereço. */
async function pngDoResumoCelular(eq: EquilibrioDoPrimario, r: Resumo): Promise<Blob | null> {
  const t = tema();
  const css = getComputedStyle(document.documentElement);
  const v = (nome: string, reserva: string): string => css.getPropertyValue(nome).trim() || reserva;
  const familia = getComputedStyle(document.body).fontFamily;
  const fonte = (peso: number, px: number): string => `${peso} ${px}px ${familia}`;
  const { w } = CELULAR;
  const m = 40;
  const util = w - 2 * m;
  const ultimo = r.anos[r.anos.length - 1] ?? 2035;
  const u = r.anos.length - 1;
  const p = (x: number | undefined): string => `${sinal(x ?? 0, 2)} %`;

  const medidor = document.createElement("canvas").getContext("2d");
  if (!medidor) return null;
  medidor.font = fonte(700, 36);
  const titulo = linhasDoTexto(medidor, r.titulo, util);
  const linhas = linhasDoResumo(r);
  medidor.font = fonte(400, 15);
  const itens = linhas.map((l) => ({ ...l, texto: linhasDoTexto(medidor, l.nome, util - 104).slice(0, 3) }));
  medidor.font = fonte(400, 11.5);
  const notaTexto =
    `Partida: ${r.partida}. Governo Central, % do PIB. Efeitos somados sem interação` +
    (r.marcadas.some((x) => x.propria) ? "; * cálculo próprio" : "") +
    ". Fontes de cada proposta no simulador.";
  const nota = linhasDoTexto(medidor, notaTexto, util);

  const altTitulo = titulo.length * 42;
  const altNumeros = 108;
  const altLinha = 144;
  const altLista = itens.length ? 28 + itens.reduce((s, l) => s + l.texto.length * 20 + 10, 0) : 24;
  const altConvite = 104;
  const altNota = nota.length * 16;
  const conteudo =
    6 + 34 + 46 + 22 + altTitulo + 8 + 20 + 22 + altNumeros + 20 + altLinha + 18 + altLista + 18 + altNota + 16 + altConvite + m;
  const h = Math.max(CELULAR.h, Math.ceil(conteudo));
  // Sobra espaço numa lista curta: ele vai para entre os blocos, e o convite fica no pé.
  const folga = Math.max(0, (h - conteudo) / 4);

  const canvas = document.createElement("canvas");
  canvas.width = w * 2;
  canvas.height = h * 2;
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;
  ctx.scale(2, 2);
  ctx.fillStyle = t.superficie || "#fdfcf7";
  ctx.fillRect(0, 0, w, h);
  ctx.fillStyle = t.verde || "#00853a";
  ctx.fillRect(0, 0, w, 6);
  ctx.textBaseline = "top";
  ctx.textAlign = "left";

  // A marca no topo.
  let y = 6 + 34;
  const marca = (x: number, yy: number, lado: number): void => {
    ctx.fillStyle = "#ffd400";
    ctx.beginPath();
    ctx.moveTo(x + lado / 2, yy);
    ctx.lineTo(x + lado, yy + lado / 2);
    ctx.lineTo(x + lado / 2, yy + lado);
    ctx.lineTo(x, yy + lado / 2);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = "#0b2a6f";
    ctx.beginPath();
    ctx.arc(x + lado / 2, yy + lado / 2, lado / 4, 0, Math.PI * 2);
    ctx.fill();
  };
  marca(m, y - 2, 20);
  ctx.fillStyle = t.tinta;
  ctx.font = fonte(600, 16);
  ctx.fillText("sacibras", m + 28, y);
  const larguraNome = ctx.measureText("sacibras").width;
  ctx.fillStyle = t.tinta2;
  ctx.font = fonte(400, 16);
  ctx.fillText("· Equilibre o primário", m + 34 + larguraNome, y);
  y += 46;

  ctx.fillStyle = t.verde;
  ctx.font = fonte(600, 13);
  ctx.fillText("MEU PLANO PARA O PRIMÁRIO", m, y);
  y += 22;
  ctx.fillStyle = t.tinta;
  ctx.font = fonte(700, 36);
  for (const l of titulo) {
    ctx.fillText(l, m, y);
    y += 42;
  }
  y += 8;
  ctx.fillStyle = t.tinta2;
  ctx.font = fonte(400, 15);
  ctx.fillText(`Governo Central, de ${eq.ano} a ${ultimo}, com as minhas escolhas`, m, y);
  y += 20 + 22 + folga;

  // Os dois números: a dívida no fim e o primário no começo, contra a trajetória atual.
  const gap = 14;
  const larg = (util - gap) / 2;
  const numeros: [string, string, string][] = [
    [`Dívida bruta em ${ultimo}, % do PIB`, `${numero(r.divida, 1)} %`, `${numero(r.dividaSem, 1)} % sem as escolhas`],
    [`Primário em ${eq.ano}, % do PIB`, p(r.com[0]), `${p(r.sem[0])} sem as escolhas`],
  ];
  numeros.forEach(([rotulo, valor, sem], i) => {
    const x = m + i * (larg + gap);
    ctx.fillStyle = t.verdeClaro || v("--verde-claro", "#e3f0e6");
    ctx.beginPath();
    ctx.roundRect(x, y, larg, altNumeros, 12);
    ctx.fill();
    ctx.fillStyle = t.tinta2;
    ctx.font = fonte(500, 13);
    ctx.fillText(rotulo, x + 16, y + 14);
    ctx.fillStyle = t.tinta;
    ctx.font = fonte(700, 34);
    ctx.fillText(valor, x + 16, y + 36);
    ctx.fillStyle = t.tinta2;
    ctx.font = fonte(400, 13);
    ctx.fillText(sem, x + 16, y + 80);
  });
  y += altNumeros + 20 + folga;

  // A linha do primário, com e sem as escolhas.
  ctx.font = fonte(400, 13);
  ctx.lineWidth = 3;
  ctx.strokeStyle = t.verde;
  ctx.beginPath();
  ctx.moveTo(m, y + 8);
  ctx.lineTo(m + 18, y + 8);
  ctx.stroke();
  ctx.fillStyle = t.tinta2;
  ctx.fillText("Com as escolhas", m + 24, y);
  const xs = m + 24 + ctx.measureText("Com as escolhas").width + 18;
  ctx.lineWidth = 2;
  ctx.strokeStyle = t.tinta3;
  ctx.setLineDash([5, 4]);
  ctx.beginPath();
  ctx.moveTo(xs, y + 8);
  ctx.lineTo(xs + 18, y + 8);
  ctx.stroke();
  ctx.setLineDash([]);
  ctx.fillText(`Trajetória atual (${r.atual})`, xs + 24, y);
  const topo = y + 26;
  const todos = [...r.com, ...r.sem, 0];
  const min = Math.min(...todos);
  const max = Math.max(...todos);
  const folgaY = (max - min || 1) * 0.12;
  const e = 38;
  const alto = altLinha - 26 - 26;
  const yDe = (x: number): number => topo + ((max + folgaY - x) / (max - min + 2 * folgaY)) * alto;
  const xDe = (i: number): number => m + e + (i / Math.max(1, u)) * (util - e - 8);
  ctx.strokeStyle = t.eixo || t.tinta3;
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(m + e, yDe(0));
  ctx.lineTo(m + util - 8, yDe(0));
  ctx.stroke();
  ctx.fillStyle = t.tinta3;
  ctx.font = fonte(400, 12);
  ctx.textAlign = "right";
  ctx.textBaseline = "middle";
  ctx.fillText("0 %", m + e - 6, yDe(0));
  const tracar = (s: number[], cor: string, largura: number, tracejado: boolean): void => {
    ctx.strokeStyle = cor;
    ctx.lineWidth = largura;
    ctx.setLineDash(tracejado ? [6, 5] : []);
    ctx.beginPath();
    s.forEach((x, i) => (i ? ctx.lineTo(xDe(i), yDe(x)) : ctx.moveTo(xDe(i), yDe(x))));
    ctx.stroke();
    ctx.setLineDash([]);
  };
  tracar(r.sem, t.tinta3, 2, true);
  tracar(r.com, t.verde, 3.5, false);
  ctx.fillStyle = t.verde;
  ctx.beginPath();
  ctx.arc(xDe(u), yDe(r.com[u] ?? 0), 5, 0, 2 * Math.PI);
  ctx.fill();
  ctx.fillStyle = t.tinta3;
  ctx.textAlign = "center";
  ctx.textBaseline = "top";
  r.anos.forEach((a, i) => {
    if (i !== 0 && i !== u && i % 2) return;
    ctx.fillText(String(a), xDe(i), topo + alto + 10);
  });
  ctx.textAlign = "left";
  y += altLinha + 18 + folga;

  // As principais escolhas.
  ctx.fillStyle = t.tinta2;
  ctx.font = fonte(500, 14);
  if (!itens.length) {
    ctx.fillText("Nenhuma proposta escolhida ainda.", m, y);
  } else {
    ctx.fillText(`As principais escolhas, pelo efeito em ${eq.ano}`, m, y);
    y += 28;
    for (const l of itens) {
      if (l.forte) {
        ctx.strokeStyle = t.fio;
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(m, y - 6);
        ctx.lineTo(m + util, y - 6);
        ctx.stroke();
      }
      ctx.fillStyle = t.tinta;
      ctx.font = fonte(l.forte ? 600 : 400, 15);
      l.texto.forEach((linha, i) => ctx.fillText(linha, m, y + i * 20));
      ctx.textAlign = "right";
      ctx.fillStyle = l.efeito < -0.005 ? v("--vermelho", "#b42318") : t.verde;
      ctx.font = fonte(700, 15);
      ctx.fillText(biSinal(l.efeito), m + util, y);
      ctx.textAlign = "left";
      y += l.texto.length * 20 + 10;
    }
  }

  // A nota e, no pé, o convite com o endereço.
  const yConvite = h - m - altConvite;
  let yn = yConvite - 16 - altNota;
  ctx.fillStyle = t.tinta3;
  ctx.font = fonte(400, 11.5);
  for (const l of nota) {
    ctx.fillText(l, m, yn);
    yn += 16;
  }
  ctx.fillStyle = t.verde;
  ctx.beginPath();
  ctx.roundRect(m, yConvite, util, altConvite, 14);
  ctx.fill();
  ctx.fillStyle = "#ffffff";
  ctx.font = fonte(700, 21);
  ctx.fillText("Faça o seu plano no simulador", m + 20, yConvite + 18);
  ctx.font = fonte(600, 17);
  ctx.fillText(__ENDERECO__, m + 20, yConvite + 48);
  ctx.globalAlpha = 0.85;
  ctx.font = fonte(400, 14);
  ctx.fillText("Laboratório › Equilibre o primário", m + 20, yConvite + 74);
  ctx.globalAlpha = 1;

  return new Promise<Blob | null>((ok) => canvas.toBlob(ok, "image/png"));
}

/** "Compartilhar" (a imagem em pé e o link, pelo menu do celular, ou o link copiado onde o
 *  navegador não compartilha) e "Imagem para celular" (a mesma imagem, baixada). A imagem
 *  começa a sair no toque, para o menu abrir ainda dentro dele (o Safari exige). */
function botoesDeCompartilhar(
  obter: () => { eq: EquilibrioDoPrimario; r: Resumo } | null,
): HTMLButtonElement[] {
  let feita: { r: Resumo; blob: Promise<Blob | null> } | null = null;
  const imagem = (): Promise<Blob | null> | null => {
    const o = obter();
    if (!o) return null;
    if (feita?.r !== o.r) feita = { r: o.r, blob: pngDoResumoCelular(o.eq, o.r) };
    return feita.blob;
  };
  const sabeCompartilhar = typeof navigator.share === "function";
  const compartilhar = el("button", "principal", sabeCompartilhar ? "Compartilhar" : "Copiar link");
  compartilhar.type = "button";
  compartilhar.title = sabeCompartilhar
    ? "Mandar a imagem das suas escolhas e o link do simulador"
    : "Copiar o link do simulador, com uma frase sobre as suas escolhas";
  let volta = 0;
  const avisar = (texto: string): void => {
    compartilhar.textContent = texto;
    window.clearTimeout(volta);
    volta = window.setTimeout(
      () => (compartilhar.textContent = sabeCompartilhar ? "Compartilhar" : "Copiar link"),
      2000,
    );
  };
  compartilhar.addEventListener("pointerdown", () => void imagem());
  compartilhar.addEventListener("click", () => {
    const o = obter();
    if (!o) return;
    const url = enderecoDoSimulador();
    const frase = `${o.r.titulo} com as minhas escolhas. Faça o seu plano no simulador do sacibras:`;
    const copiarLink = (): void => {
      if (!navigator.clipboard?.writeText) {
        avisar("Não deu: copie o endereço");
        return;
      }
      navigator.clipboard
        .writeText(`${frase} ${url}`)
        .then(() => avisar("Link copiado ✓"))
        .catch(() => avisar("Não deu: copie o endereço"));
    };
    if (!sabeCompartilhar) {
      copiarLink();
      return;
    }
    const titulo = "Meu plano para o primário";
    void (imagem() ?? Promise.resolve(null))
      .then((blob) => {
        const arquivo = blob ? new File([blob], "meu-plano-do-primario.png", { type: "image/png" }) : null;
        // Com arquivo, alguns apps largam o `url`: o endereço vai também no texto.
        if (arquivo && navigator.canShare?.({ files: [arquivo] })) {
          return navigator.share({ title: titulo, text: `${frase} ${url}`, files: [arquivo] });
        }
        return navigator.share({ title: titulo, text: frase, url });
      })
      .catch((erro: unknown) => {
        if (erro instanceof DOMException && erro.name === "AbortError") return;
        copiarLink();
      });
  });
  const baixar = el("button", "", "Imagem para celular");
  baixar.type = "button";
  baixar.title = "Baixar o resumo em pé, no formato da tela do celular";
  baixar.addEventListener("click", () => {
    void imagem()?.then((blob) => {
      if (!blob) return;
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "meu-plano-do-primario-celular.png";
      a.click();
      window.setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    });
  });
  return [compartilhar, baixar];
}
