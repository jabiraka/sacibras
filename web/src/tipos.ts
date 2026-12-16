// Espelho de builder/src/sacibras/schema.py. Datas vêm como "AAAA-MM-DD".

export type Periodicidade = "D" | "M" | "T" | "A";
export type Papel = "realizado" | "consenso" | "previsao" | "referencia";
export type Procedencia = "oficial" | "mercado" | "calculado";

export interface Serie {
  id: string;
  nome: string;
  pontos: [string, number | null][];
  papel: Papel;
  tracejado_desde: string | null;
  /** Só no navegador: a casa da paleta (0–5), para a cor seguir o país e não a ordem. */
  cor?: number;
}

/** Outra métrica do mesmo gráfico, na lista "Métrica" (o teste de estresse). */
export interface VarianteGrafico {
  id: string;
  rotulo: string;
  titulo: string;
  unidade: string;
  casas: number;
  periodicidade: Periodicidade;
  series: Serie[];
  linhas: { valor: number; rotulo: string }[];
  nota: string;
  /** Quando a métrica vem de outra fonte (o PIB, o IPCA); vazio, vale a do gráfico. */
  fonte?: string;
  /** As barras de erro desta métrica; ausente (null), valem as do gráfico. */
  intervalos?: Grafico["intervalos"] | null;
}

export interface Grafico {
  id: string;
  titulo: string;
  subtitulo: string;
  /** O que o gráfico mostra hoje, em uma frase, escrita pelo builder. */
  manchete?: string;
  tipo: "linha" | "area" | "barras" | "empilhado" | "degrau" | "curva";
  /** No empilhado: o id da série que é a soma das barras, desenhada como linha por cima. */
  total?: string;
  unidade: string;
  casas: number;
  periodicidade: Periodicidade;
  series: Serie[];
  faixa: { nome: string; pontos: [string, number, number][] } | null;
  intervalos: {
    nome: string;
    serie: string;
    pontos: [string, number, number][];
    /** A parte grossa da barra (a faixa de 50 %), quando há. */
    meio?: [string, number, number][];
    nome_meio?: string;
  }[];
  linhas: { valor: number; rotulo: string }[];
  marcas_y?: { valor: number; rotulo: string }[];
  /** "meses": o eixo conta meses de uma marca (jan/2000 é o mês 0), não datas. */
  eixo?: "tempo" | "meses";
  /** No eixo "meses", o nome do mês zero. */
  marco?: string;
  /** No eixo "meses", o nome de cada ponto em vez de "mês k" (o mês k leva `rotulos_x[k]`):
   * eixo de categorias, como os décimos de renda. */
  rotulos_x?: string[];
  janela_anos: number | null;
  fonte: string;
  nota: string;
  largura: "meia" | "inteira";
  piramide?: Piramide | null;
  dispersao?: Dispersao | null;
  /** Só na página inicial: o assunto de onde o gráfico veio. */
  secao?: string;
  /** Por que não há CSV nem PNG (dado privado cujos termos vedam reproduzir; licencas.py). */
  sem_download?: string;
  /** Gráficos parecidos no mesmo lugar, na lista "Gráfico" (organizacao.py, `juntos`). */
  alternativas?: Grafico[];
  /** O nome curto na lista; vazio, vale o título. */
  rotulo_opcao?: string;
  /** Outras métricas do gráfico, na lista "Métrica"; a primeira é a que abre. */
  variantes?: VarianteGrafico[];
  /** O nome da lista das variantes ("Métrica", ou "Ver em" quando só troca a unidade). */
  rotulo_variantes?: string;
  /** A pessoa liga e desliga cada série que não é de consenso (fichas em cima do gráfico). */
  escolher_series?: boolean;
}

/** Um ponto por país: uma métrica em cada eixo (`chave` é o ISO3; o Brasil é BRA). */
export interface Dispersao {
  eixo_x: { nome: string; unidade: string; casas: number };
  eixo_y: { nome: string; unidade: string; casas: number };
  pontos: { chave: string; nome: string; x: number; y: number }[];
  correlacao: number | null;
  /** A chave do ponto em verde ("BRA", ou o ano mais novo) e os nomes da legenda e da tabela. */
  destaque?: string;
  nome_destaque?: string;
  nome_outros?: string;
  coluna?: string;
  rotular_todos?: boolean;
}

/** Pessoas por sexo e grupo de idade (mil), um ano por linha de `homens`/`mulheres`. */
export interface Piramide {
  grupos: string[];
  anos: number[];
  homens: number[][];
  mulheres: number[][];
  ano_inicial: number;
  ano_contorno: number;
  primeiro_ano_projetado: number;
}

export interface Cartao {
  id: string;
  rotulo: string;
  valor: number;
  unidade: string;
  casas: number;
  referencia: string;
  periodicidade: Periodicidade;
  detalhe: string;
  texto?: string;
  anterior: number | null;
  anterior_rotulo: string;
  fonte: string;
  procedencia: Procedencia;
  mini: [string, number][];
  secao: string;
  meta: { centro: number; inferior: number; superior: number; norma: string } | null;
  ao_vivo: { tipo: "sgs" | "sidra"; codigo: number | null; caminho: string; escala: number } | null;
}

export interface LinhaTabela {
  rotulo: string;
  valores: (number | null)[];
  unidade: string;
  casas: number;
  fonte: string;
  textos?: string[];
  /** O bloco da linha ("Quem comprou"): vira uma linha de título quando muda. */
  grupo?: string;
}

/** Um período que a pessoa escolhe na lista (um trimestre, um ano). */
export interface VisaoTabela {
  rotulo: string;
  grupo: string;
  subtitulo: string;
  colunas: string[];
  linhas: LinhaTabela[];
}

export interface Tabela {
  id: string;
  titulo: string;
  subtitulo: string;
  colunas: string[];
  linhas: LinhaTabela[];
  fonte: string;
  nota: string;
  visoes?: VisaoTabela[];
  rotulo_visoes?: string;
  /** Tabelas parecidas no mesmo lugar, na lista "Tabela". */
  alternativas?: Tabela[];
  rotulo_opcao?: string;
  /** "tabela": abre como tabela, sem a lista "Ver como"; vazio, abre na primeira vista que cabe. */
  vista?: string;
}

export interface SimuladorDivida {
  ano_inicial: number;
  divida_inicial: number;
  anos: number[];
  juro: number[];
  crescimento: number[];
  inflacao: number[];
  primario: number[];
  focus_divida: (number | null)[];
  realizado: [string, number][];
  fonte: string;
  nota: string;
}

/** Um botão do simulador da LDO: os três controles, em pp contra o projeto. */
export interface CenarioDaLDO {
  rotulo: string;
  crescimento: number;
  juro: number;
  primario: number;
}

/** A dívida com as metas do projeto da LDO; a linha de base é a do governo. */
export interface SimuladorLDO {
  projeto: string;
  ano_inicial: number;
  divida_inicial: number;
  anos: number[];
  juro: number[];
  crescimento: number[];
  deflator: number[];
  primario: number[];
  sobra: number[];
  meta: (number | null)[];
  governo_divida: number[];
  focus_divida: (number | null)[];
  realizado: [string, number][];
  /** Quanto o primário ficou abaixo da meta: menor, média e maior da faixa de 90 %. */
  erro_da_historia: [number, number, number];
  cenarios: CenarioDaLDO[];
  fonte: string;
  nota: string;
  /** O simulador das propostas para o primário do primeiro ano, na mesma parte. */
  equilibrio?: EquilibrioDoPrimario | null;
}

/** Uma escolha do simulador do primário: o efeito no ano, em R$ bi (positivo melhora). */
export interface PropostaDoPrimario {
  id: string;
  nome: string;
  grupo: string;
  efeito: number;
  faixa: [number, number] | null;
  /** Se vale também depois de 2030. */
  permanente: boolean;
  conta: string;
  propria: boolean;
  fonte: string;
  /** Como o efeito anda no tempo, em poucas palavras ("todo ano", "só em 2027"). */
  quando: string;
  /** O efeito em cada ano de `EquilibrioDoPrimario.anos`, em % do PIB. */
  serie: number[];
  /** O botão de deslizar, quando a proposta tem margem para ajustar. */
  ajuste?: AjusteDaProposta | null;
  /** A peça do site sobre o mesmo gasto. */
  ver?: Elo | null;
  /** O que a proposta é, em palavras simples. */
  explica?: string;
  /** Se melhora o primário com mais imposto ("receita") ou com menos gasto ("gasto"). */
  lado?: "receita" | "gasto";
}

/** Efeito e série valem no `padrao` e mudam na proporção de (valor − zero) / (padrao − zero). */
export interface AjusteDaProposta {
  rotulo: string;
  /** O valor ao lado do nome, com "{v}" no lugar do número. */
  formato: string;
  minimo: number;
  maximo: number;
  passo: number;
  padrao: number;
  zero: number;
}

/** Equilibre o primário (Caio, 13/12/2026): ponto de partida, propostas e as duas réguas. */
export interface EquilibrioDoPrimario {
  ano: number;
  /** PIB nominal do ano no projeto do orçamento (R$ bi). */
  pib: number;
  /** O primário sem as propostas: em R$ bi no primeiro ano e, ano a ano, em % do PIB. */
  partidas: { rotulo: string; valor: number; trajetoria: number[]; explica?: string }[];
  /** O que a meta deixa descontar (R$ bi). */
  desconto_meta: number;
  meta: number;
  meta_piso: number;
  /** O primário que para a dívida no ano (% do PIB, do governo). */
  estabiliza: number;
  propostas: PropostaDoPrimario[];
  /** Os grupos das propostas, na ordem da tela, com o que cada um é. */
  grupos?: { nome: string; explica: string }[];
  /** Os anos do gráfico ao longo do tempo (o primeiro é `ano`). */
  anos: number[];
  /** O primário que para a dívida em cada ano, pelo anexo de metas do governo (% do PIB). */
  requerido: number[];
  /** A mediana do Focus para o primário do setor público consolidado, onde existe. */
  focus_primario?: (number | null)[];
  fonte: string;
  nota: string;
}

/** Um tipo de compra na reforma do consumo: quanto da alíquota cheia paga e quanto volta. */
export interface TipoDeCompra {
  id: string;
  rotulo: string;
  /** O que entra neste tipo, por extenso (o rótulo é curto, para caber na lista). */
  descricao: string;
  /** % da alíquota cheia (100, 70, 40 ou 0). */
  paga: number;
  /** % devolvido à família de baixa renda. */
  volta_cbs: number;
  volta_ibs: number;
  norma: string;
}

export interface EtapaDaReforma {
  id: string;
  rotulo: string;
  /** Alíquotas cheias, em %; null quando o controle da alíquota decide. */
  cbs: number | null;
  ibs: number | null;
  devolve_ibs: boolean;
  aviso: string;
}

/** Quanto de IBS e CBS vai numa compra: lei lida e contas oficiais; o navegador multiplica. */
export interface SimuladorReforma {
  tipos: TipoDeCompra[];
  etapas: EtapaDaReforma[];
  etapa_inicial: string;
  aliquota: number;
  aliquota_minima: number;
  aliquota_maxima: number;
  /** A parte da alíquota cheia que é IBS, de 0 a 1. */
  parte_do_ibs: number;
  marcas: { valor: number; rotulo: string }[];
  fonte: string;
  nota: string;
  como_ler: string;
}

/** O que o BC estima para 1 pp de Selic; o navegador multiplica pela mudança escolhida. */
export interface SimuladorSelic {
  ano: number;
  focus_selic: number | null;
  focus_ipca: number | null;
  focus_dolar: number | null;
  focus_divida: number | null;
  meta: { centro: number; inferior: number; superior: number; norma: string } | null;
  /** O trimestre zero e os 16 seguintes. */
  trimestres: string[];
  selic_caminho: number[];
  ipca_agregado: number[];
  ipca_desagregado: number[];
  /** As pontas da faixa de 90 % do BC, por trimestre e por 1 pp: menos e mais efeito. */
  ipca_faixa_menor: number[];
  ipca_faixa_maior: number[];
  faixa_do_ipca: string;
  dolar_por_pp: number;
  dolar_por_pp_faixa: [number, number];
  divida_por_pp_de_selic: number;
  divida_por_1_de_dolar: number;
  divida_por_pp_de_precos: number;
  /** PIB de 12 meses, em R$ bilhões. */
  pib_em_reais: number | null;
  /** Quanto o Focus desta época costuma errar o ano seguinte: pp, % e pp do PIB. */
  erro_focus_ipca: number | null;
  erro_focus_dolar: number | null;
  erro_focus_divida: number | null;
  erro_focus_desde: number | null;
  fonte: string;
  nota: string;
  como_ler: string;
}

/** Uma parte do assunto: os ids do que abre junto, numa tela só. */
export interface Subcategoria {
  id: string;
  titulo: string;
  resumo: string;
  cartoes: string[];
  graficos: string[];
  tabelas: string[];
  extras: (
    | "simulador"
    | "simulador-selic"
    | "simulador-reforma"
    | "simulador-ldo"
    | "equilibrio-primario"
    | "alertas"
    | "salario-minimo"
    | "fichas-estatais"
    | "fichas-estaduais"
  )[];
  /** Atalhos para partes de outros assuntos ("Veja também"). */
  veja?: Elo[];
  /** Por que o dado está aqui, o que mostra agora e o efeito (`historias.py` no builder). */
  historia?: Historia | null;
}

export interface Historia {
  por_que: string;
  agora: string;
  efeito: string;
}

export interface Elo {
  endereco: string;
  titulo: string;
  resumo: string;
}

/** Uma estatal federal por dentro (Sest, anexo I): quatro números, o gráfico e a tabela. */
export interface FichaEstatal {
  id: string;
  nome: string;
  nome_completo: string;
  setor: string;
  descricao: string;
  cartoes: Cartao[];
  grafico: Grafico;
  tabela: Tabela;
}

export interface FichasEstatais {
  fichas: FichaEstatal[];
  primeira: string;
  gerado_em: string;
}

export interface Secao {
  id: string;
  titulo: string;
  resumo: string;
  /** Vazia (ou ausente, num JSON antigo): o assunto abre inteiro. */
  subcategorias?: Subcategoria[];
  cartoes: Cartao[];
  graficos: Grafico[];
  tabelas: Tabela[];
  simulador: SimuladorDivida | null;
  simulador_selic?: SimuladorSelic | null;
  simulador_reforma?: SimuladorReforma | null;
  simulador_ldo?: SimuladorLDO | null;
  salario_minimo?: ComparadorSalario | null;
  /** Contas públicas › Estatais: o arquivo das fichas, lido só quando a parte abre. */
  arquivo_estatais?: string;
  /** O mesmo para as estatais dos estados, lido só quando a caixa delas abre. */
  arquivo_estaduais?: string;
  alertas?: Alerta[];
  /** Só no resumo: o que saiu por último, contra o Focus (saiu.ts). */
  saiu?: Divulgado[];
  gerado_em: string;
}

/** Um número que saiu, contra a última mediana do Focus antes dele. */
export interface Divulgado {
  id: string;
  nome: string;
  secao: string;
  referencia: string;
  periodo: string;
  nota: string;
  valor: number;
  unidade: string;
  casas: number;
  esperado: number | null;
  esperado_em: string | null;
  surpresa: number | null;
  erro_de_costume: number | null;
  divulgacoes: number;
  fonte: string;
}

/** O salário mínimo contra a inflação no período escolhido (salario-minimo.ts). */
export interface ComparadorSalario {
  /** [mês, salário mínimo em R$ da época, nível do IPCA no fim do mês]. */
  meses: [string, number, number][];
  prazos: number[];
  fonte: string;
  nota: string;
}

/** Um indicador do painel de alerta: o valor de hoje na régua da própria história. */
export interface Alerta {
  id: string;
  grupo: string;
  nome: string;
  valor: number;
  unidade: string;
  casas: number;
  referencia: string;
  periodicidade: Periodicidade;
  pior_quando: "alto" | "baixo";
  pior_que: number;
  minimo: number;
  maximo: number;
  mediana: number;
  desde: string;
  limite: { valor: number; rotulo: string } | null;
  fonte: string;
  procedencia: Procedencia;
  significa?: string;
  por_que?: string;
  pode_levar?: string;
  ha_um_ano?: number | null;
  ha_um_ano_em?: string | null;
  pior_que_ha_um_ano?: number | null;
}

export interface Pais {
  iso3: string;
  nome: string;
  grupo: "america_latina" | "avancados" | "emergentes" | "agregado";
}

export interface MetricaMundo {
  id: string;
  nome: string;
  descricao: string;
  unidade: string;
  casas: number;
  maior_e_melhor: boolean | null;
  fonte: string;
  anos: number[];
  primeiro_ano_projetado: number | null;
  valores: Record<string, (number | null)[]>;
  /** Por país e ano: null é dado do ano; "projecao" e "nowcast" são estimativa da fonte. */
  estimativas?: Record<string, (string | null)[]>;
}

export interface GrupoMundo {
  iso3: string;
  nome: string;
  membros: string[];
}

export interface Mundo {
  id: "mundo";
  titulo: string;
  resumo: string;
  paises: Pais[];
  metricas: MetricaMundo[];
  ano_corrente: number;
  edicao: string;
  grupos: GrupoMundo[];
  nomes: Record<string, string>;
  arquivo_paises: string;
  gerado_em: string;
}

export interface MundoPaises {
  id: "mundo-paises";
  metricas: MetricaMundo[];
  gerado_em: string;
}

export interface UF {
  sigla: string;
  nome: string;
  regiao: "Norte" | "Nordeste" | "Centro-Oeste" | "Sudeste" | "Sul";
}

export interface MetricaEstados {
  id: string;
  nome: string;
  descricao: string;
  unidade: string;
  casas: number;
  referencia: string;
  maior_e_melhor: boolean | null;
  fonte: string;
  valores: Record<string, number | null>;
  brasil: number | null;
  limites: { valor: number; rotulo: string }[];
  /** O assunto da métrica: junta as opções na lista e as colunas na tabela completa. */
  grupo?: string;
  /** Só em previsão: a faixa onde o número oficial costuma cair, por UF. */
  intervalos?: Record<string, [number, number]>;
  /** UFs cujo valor é estimativa por regra nossa. */
  estimados?: string[];
  /** A faixa de erro em palavras. */
  como_ler?: string;
  /** Só no crescimento do PIB: {sigla ou "BR": {ano: índice de volume}}, para escolher a janela. */
  anuais?: Record<string, Record<string, number>>;
  /** O primeiro ano de `anuais` que é prévia (IBC-R), não número do IBGE. */
  ano_previsto?: number | null;
  /** Quando o resultado é um nome (a nota CAPAG): o nome de cada valor. */
  marcas?: { valor: number; rotulo: string }[];
  /** O cálculo próprio comparado com número oficial de outra fonte, em uma frase. */
  conferencia?: string;
  /** A métrica em cada período que a fonte tem (trimestre, ano, mês), do mais novo ao mais antigo. */
  periodos?: PeriodoDaMetrica[];
  /** O nome da lista dos períodos: "Trimestre", "Ano", "Mês". */
  nome_periodo?: string;
}

export interface PeriodoDaMetrica {
  referencia: string;
  valores: Record<string, number | null>;
  brasil: number | null;
  intervalos?: Record<string, [number, number]>;
  /** A frase do período, que vai antes da descrição ("No 2º tri/2026, o PIB do Brasil…"). */
  nota?: string;
  /** As UFs que, neste período, saem pela regra da região (o ponto vazado). */
  estimados?: string[];
}

/** Uma conta do estado no fim de cada ano: {ano: valor}. */
export interface HistoricoEstado {
  id: string;
  titulo: string;
  unidade: string;
  casas: number;
  pontos: Record<string, number>;
  fonte: string;
  nota: string;
  linhas: { valor: number; rotulo: string }[];
}

export interface BlocoDeConta {
  id: string;
  titulo: string;
  descricao: string;
  unidade: string;
  referencia: string;
  fonte: string;
  fatias: { nome: string; valor: number }[];
  total: number | null;
  /** Falso quando as partes mudam de estado para estado (produtos, países): sem médias. */
  compara?: boolean;
}

export interface ContasEstado {
  uf: string;
  nome: string;
  blocos: BlocoDeConta[];
  numeros: Cartao[];
  historico?: HistoricoEstado[];
  piramide?: Piramide | null;
  fonte_piramide?: string;
}

export interface EstadosContas {
  id: "estados-contas";
  contas: Record<string, ContasEstado>;
  /** {id do histórico: {ano: a soma dos estados}}. */
  historico_brasil?: Record<string, Record<string, number>>;
  gerado_em: string;
}

export interface Estados {
  id: "estados";
  titulo: string;
  resumo: string;
  ufs: UF[];
  metricas: MetricaEstados[];
  arquivo_contas: string;
  subcategorias?: Subcategoria[];
  /** As capitais contra os limites da lei (Perto dos limites). */
  capitais?: Capitais | null;
  gerado_em: string;
}

export interface Capitais {
  /** {sigla da UF: nome da capital}. */
  nomes: Record<string, string>;
  metricas: MetricaEstados[];
}

export interface ItemSecao {
  id: string;
  titulo: string;
  arquivo: string;
  resumo: string;
  ok: boolean;
  erro: string;
  subcategorias?: { id: string; titulo: string }[];
  /** O que veio da rodada anterior porque uma fonte da seção falhou nesta (ids). */
  mantidos?: string[];
}

export interface Categoria {
  id: string;
  titulo: string;
  secoes: string[];
}

/** Uma explicação dentro de uma pergunta: a frase, os números e o gráfico que a medem. */
export interface BlocoPergunta {
  titulo: string;
  texto: string;
  numeros: Cartao[];
  grafico: Grafico | null;
  tabela?: Tabela | null;
  assunto: string;
  assunto_titulo: string;
  elo: string;
}

export interface Pergunta {
  id: string;
  titulo: string;
  resposta: string;
  numeros: Cartao[];
  blocos: BlocoPergunta[];
  conclusao?: string;
}

export interface Perguntas {
  perguntas: Pergunta[];
  gerado_em: string;
}

export interface ItemPergunta {
  id: string;
  titulo: string;
  resposta: string;
  /** O nome do tema: a entrada, o menu e o pé da pergunta agrupam por ele. */
  tema?: string;
}

export interface Painel {
  gerado_em: string;
  secoes: ItemSecao[];
  categorias?: Categoria[];
  perguntas?: ItemPergunta[];
  /** Assunto que deixou de existir → o assunto em que ele entrou. */
  antigos?: Record<string, string>;
  fontes: { fonte: string; ok: boolean; detalhe: string }[];
}
