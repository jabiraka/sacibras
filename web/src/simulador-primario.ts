// Equilibre o primário de 2027 (Caio, 13/12/2026: "colocar uma simulação pra balancear o
// primário, onde a pessoa escolhe algumas propostas e isso afeta o déficit"). A pessoa parte do
// primário do projeto de orçamento (ou da projeção da IFI), marca propostas e vê o resultado
// contra a meta, contra o piso da meta e contra o primário que faria a dívida parar de subir.
// Os efeitos vêm do builder (relatorios.PROPOSTAS_2027), com a fonte de cada um; os que são
// cálculo próprio dizem isso. Os efeitos somam como se um não mexesse no outro.

import { numero, sinal } from "./formato";
import { botoesDaImagem, type Desenho, type Figura } from "./grafico";
import { fonteComEnderecos } from "./fontes";
import { el } from "./pecas";
import { ate, trajetoriaDaLDO } from "./simulador-ldo";
import type { EquilibrioDoPrimario, PropostaDoPrimario, SimuladorLDO } from "./tipos";

/** O resultado das escolhas, nas contas que o painel e a imagem mostram. */
export interface Conta {
  partida: number;
  soma: number;
  resultado: number;
  /** O resultado como a meta o mede: sem os precatórios que a lei deixa descontar. */
  paraMeta: number;
  /** O primário (no conceito do resultado) que cumpre a meta, o piso e o que estabiliza. */
  marcos: { meta: number; piso: number; estabiliza: number };
  /** Quanto as propostas permanentes somam, em % do PIB. */
  permanentes: number;
}

export function contaDoEquilibrio(
  eq: EquilibrioDoPrimario,
  partida: number,
  escolhidas: Set<string>,
): Conta {
  const marcadas = eq.propostas.filter((p) => escolhidas.has(p.id));
  const soma = marcadas.reduce((a, p) => a + p.efeito, 0);
  const resultado = partida + soma;
  const permanentes = marcadas.filter((p) => p.permanente).reduce((a, p) => a + p.efeito, 0);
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
    permanentes: (permanentes / eq.pib) * 100,
  };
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

export function montarEquilibrio(eq: EquilibrioDoPrimario, sim: SimuladorLDO): HTMLElement[] {
  const painel = el("div", "simulador equilibrio");
  const escolhidas = new Set<string>();
  let partida = eq.partidas[0]?.valor ?? 0;
  let rotuloPartida = eq.partidas[0]?.rotulo ?? "";

  // De onde parte: o projeto do governo ou a projeção da IFI.
  const linhaPartida = el("label", "controle");
  const rotulo = el("span", "controle-rotulo", `Primário de ${eq.ano} antes das propostas`);
  rotulo.append(el("small", "", "do Governo Central, sem descontos"));
  const lista = el("select", "escolha");
  lista.id = "equilibrio-partida";
  eq.partidas.forEach((p, i) => {
    const o = el("option", "", `${p.rotulo}: ${bi(p.valor)}`);
    o.value = String(i);
    lista.append(o);
  });
  lista.addEventListener("change", () => {
    const p = eq.partidas[Number(lista.value)];
    if (!p) return;
    partida = p.valor;
    rotuloPartida = p.rotulo;
    pintar();
  });
  linhaPartida.append(rotulo, lista);

  // Atalhos.
  const atalhos = el("div", "cenarios");
  const caixas = new Map<string, HTMLInputElement>();
  const marcarSo = (ids: string[]): void => {
    escolhidas.clear();
    ids.forEach((id) => escolhidas.add(id));
    for (const [id, c] of caixas) c.checked = escolhidas.has(id);
    pintar();
  };
  const primeiroGrupo = eq.propostas[0]?.grupo ?? "";
  const doPacote = eq.propostas.filter((p) => p.grupo === primeiroGrupo).map((p) => p.id);
  const pacote = el("button", "botao", "Só o pacote do governo");
  pacote.type = "button";
  pacote.addEventListener("click", () => marcarSo(doPacote));
  const limpar = el("button", "botao", "Limpar");
  limpar.type = "button";
  limpar.addEventListener("click", () => marcarSo([]));
  atalhos.append(pacote, limpar);

  // As propostas, por grupo.
  const grupos = el("div", "equilibrio-grupos");
  const nomesDosGrupos = [...new Set(eq.propostas.map((p) => p.grupo))];
  for (const g of nomesDosGrupos) {
    const bloco = el("fieldset", "equilibrio-grupo");
    bloco.append(el("legend", "", g));
    for (const p of eq.propostas.filter((x) => x.grupo === g)) {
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
      cabeca.append(
        el("span", "", p.nome),
        el("b", p.efeito < 0 ? "piora" : "melhora", `${biSinal(p.efeito)} (${pct(eq, p.efeito)})`),
      );
      // A faixa já está na conta, escrita por quem estimou.
      const detalhe = [
        p.permanente ? "" : `só em ${eq.ano}`,
        p.propria ? "cálculo próprio" : "",
      ].filter(Boolean);
      const conta = el("small", "", p.conta + (detalhe.length ? ` (${detalhe.join("; ")})` : ""));
      texto.append(cabeca, conta);
      linha.append(caixa, texto);
      bloco.append(linha);
    }
    grupos.append(bloco);
  }

  const resultado = el("p", "posicao");
  const meta = el("p", "posicao");
  const estabiliza = el("p", "posicao");
  const divida = el("p", "posicao");
  const tela = el("div");
  const nota = el("p", "nota", eq.nota);

  // A dívida: as propostas permanentes valem todo ano, na conta do simulador da LDO.
  const fimDaDivida = Math.min(2035, sim.anos[sim.anos.length - 1] ?? 2035);
  const ateFim = ate(sim, fimDaDivida);
  const semNada = trajetoriaDaLDO(ateFim, { crescimento: 0, juro: 0, primario: 0 });
  const dividaSem = semNada[semNada.length - 1] ?? sim.divida_inicial;

  let ultima: Conta = contaDoEquilibrio(eq, partida, escolhidas);
  function pintar(): void {
    const c = contaDoEquilibrio(eq, partida, escolhidas);
    ultima = c;
    resultado.replaceChildren(
      document.createTextNode(`Primário de ${eq.ano} com as suas escolhas: `),
      el("b", "", `${bi(c.resultado)} (${pct(eq, c.resultado)} do PIB)`),
      document.createTextNode(
        escolhidas.size ? `, ${biSinal(c.soma)} sobre a partida.` : ". Marque propostas abaixo.",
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
        `Para a dívida parar de subir, ${numero(eq.estabiliza, 1)} % do PIB (${bi(c.marcos.estabiliza)}): `,
      ),
      el("b", "", faltaEstabiliza <= 0 ? "alcança" : `faltam ${bi(faltaEstabiliza)}`),
      document.createTextNode("."),
    );
    if (Math.abs(c.permanentes) < 0.005) {
      divida.textContent = "";
      divida.hidden = true;
    } else {
      const t = trajetoriaDaLDO(ateFim, { crescimento: 0, juro: 0, primario: c.permanentes });
      const fim = t[t.length - 1] ?? dividaSem;
      divida.hidden = false;
      divida.replaceChildren(
        document.createTextNode(
          `Se as propostas permanentes valessem todo ano, a dívida em ${fimDaDivida}: `,
        ),
        el("b", "", `${numero(fim, 1)} % do PIB`),
        document.createTextNode(` (${numero(dividaSem, 1)} % com as metas do projeto).`),
      );
    }
    tela.replaceChildren(regua(c));
  }
  pintar();

  const marcadas = (): PropostaDoPrimario[] => eq.propostas.filter((p) => escolhidas.has(p.id));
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

  painel.append(linhaPartida, atalhos, grupos);
  return [painel, resultado, meta, estabiliza, divida, tela, nota, pe];
}
