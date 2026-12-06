// Outras formas de ver a mesma tabela (Caio, 06/12/2026: *"acho que tem mtas tabelas [...]
// outras formas de visualizar o mesmo dado da tabela"*). Cada vista diz se cabe na tabela
// aberta (`pode`) e se monta sozinha, com os controles dela; a tela põe a lista "Ver como"
// com a "Tabela" e as vistas que cabem, e abre na primeira vista que cabe (a tabela fica a
// um clique). O PNG sai da vista aberta: cada uma traz o seu `desenho`.
import type { Desenho } from "./grafico";
import type { TabelaAberta } from "./tabela-export";

export interface VistaMontada {
  /** O que vai na tela no lugar da tabela. */
  no: HTMLElement;
  /** A imagem do que está na tela agora (com a coluna escolhida, se a vista tem lista). */
  desenho: () => Desenho;
  /** O subtítulo da imagem, se a vista muda o que se lê (a coluna escolhida). */
  sub?: () => string;
}

export interface VistaDeTabela {
  id: string;
  /** O nome na lista "Ver como": "Barras", "Evolução", "Mapa". */
  rotulo: string;
  /** Cabe nesta tabela? Só número onde a vista precisa, poucas linhas onde precisa. */
  pode: (t: TabelaAberta) => boolean;
  montar: (t: TabelaAberta) => VistaMontada;
}

const VISTAS: VistaDeTabela[] = [];

/** As vistas registram-se aqui, na ordem de preferência (a primeira que cabe abre). */
export function registrarVista(v: VistaDeTabela): void {
  if (!VISTAS.some((x) => x.id === v.id)) VISTAS.push(v);
  VISTAS.sort((a, b) => ORDEM.indexOf(a.id) - ORDEM.indexOf(b.id));
}

/** Mapa antes de evolução antes de barras: a forma mais específica que cabe abre primeiro. */
const ORDEM = ["mapa", "evolucao", "barras"];

export function vistasQueCabem(t: TabelaAberta): VistaDeTabela[] {
  return VISTAS.filter((v) => {
    try {
      return v.pode(t);
    } catch {
      return false;
    }
  });
}

// ------------------------------------------------------------------ ajudas comuns

/** As linhas só de número (sem `textos`). */
export function soNumeros(t: TabelaAberta): boolean {
  return t.linhas.length > 0 && t.linhas.every((l) => !l.textos?.length);
}

/** Os rótulos de coluna que são períodos ("2024", "out/2026", "3º tri/2026", "2021–22"). */
export function ePeriodo(coluna: string): boolean {
  const c = coluna.trim();
  return (
    /^\d{4}$/.test(c) ||
    /^[a-zç]{3}\/\d{2,4}$/i.test(c) ||
    /^\d{1}º tri\/\d{4}$/.test(c) ||
    /^\d{4}[–-]\d{2,4}$/.test(c)
  );
}
