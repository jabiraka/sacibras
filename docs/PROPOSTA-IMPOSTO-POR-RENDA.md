# Quanto de imposto cada faixa de renda paga: proposta de conta (09/12/2026)

Pedido do Caio (09/12/2026): *"Não tem nenhum estudo ou artigo com essa informação? Se não
tiver método regular, podemos fazer uma conta nossa desde que o método seja aceitável, desenhe
algo aqui [...] e me mande a proposta depois que eu falo pro sonnet implementar"*.

Este documento é o desenho. **Implementado em 09/12/2026** (Caio: *"Pode seguir seu plano e
recomendações"*, A a D como recomendado). O que mudou em relação ao desenho está na seção 9;
o resto vale como escrito.

## 1. O que já há e por que não basta

**No painel**: em Impostos › Carga tributária e quem paga, a tabela "Por faixa de renda"
(`quem-paga-irpf`, Grandes Números do IRPF) e os centis do IRPF. Os dois mostram só o Imposto de
Renda, e só de quem declara. Não mostram o imposto do consumo, que é quase metade da carga e pesa
mais embaixo.

**Fora do painel**: os estudos abaixo, **citados de memória: conferir autor, ano e número antes
de usar qualquer um**. Nenhum sai com calendário, por isso nenhum entra na tela pela regra de
15/11. Servem de **conferência** para a nossa conta, como os institutos estaduais servem ao PIB
por estado.

| Estudo | Base | Por que não entra |
|---|---|---|
| Ipea, Comunicado nº 92 (2009), "Receita pública: quem paga e como se gasta" | POF 2002-03 e 2008-09 | uma vez só, e velho |
| Ipea, Silveira e coautores, incidência por décimo (TDs de 2022 a 2024) | POF 2017-18 | uma vez só; foi o que saiu em 15/11 |
| Higgins e Pereira (2014), CEQ, *Public Finance Review* | POF 2008-09 | uma vez só; o método é o padrão da área |
| Fazenda/SPE, notas sobre o efeito distributivo da reforma (2023-24) | POF 2017-18 | uma vez só; fala da reforma, não de hoje |
| Receita, *Carga Tributária no Brasil*; Tesouro, *Carga Tributária Bruta do Governo Geral* | contas fiscais | saem todo ano, mas **por base**, não por renda |

**Conclusão**: ninguém publica com regularidade o imposto por faixa de renda somando todos os
tributos. Cabe uma conta nossa sobre dado oficial, dita como "Cálculo próprio" (regra de 15/11 e
de 25/11).

## 2. O que mudou a favor: a POF 2024-2025 saiu

O IBGE publicou os **microdados da POF 2024-2025 em 27/11/2026** (conferido em 09/12/2026 no FTP:
`ftp.ibge.gov.br/Orcamentos_Familiares/Pesquisa_de_Orcamentos_Familiares_2024_2025/Microdados/`,
`Dados_20261127.zip`, 145 MB; o FTP abre da nuvem). Pelo dicionário de variáveis, ela traz o que a
conta pede:

- **Renda e despesa de cada família**, item por item. O código do produto está no
  `Cadastro_de_Produtos.zip`, com 14 mil itens.
- **Imposto descontado do salário**, por pessoa, no registro Rendimento do Trabalho:
  previdência pública (`V05021212`), imposto de renda (`V05021222`), ISS e outros
  (`V05021232`), com as versões `_DEFLA` e a posição na ocupação (empregado privado, público,
  empregador, conta própria). Em Outros Rendimentos, a dedução `V8501`.
- **Imposto pago direto pela família**, como despesa: IPTU (20700701/02, 42800701), ITR, ITBI,
  IPVA (43100101 a 43101801), IOF (43300401), complemento de IR (43301001/02) e, como
  entrada, a restituição (50900301). O INSS recolhido por conta própria está na Despesa Coletiva
  (`V020904`).
- **Pesos de replicação** (`REP_POF_1`…, por *bootstrap*), que dão o erro da amostra sem
  biblioteca de fora.

A **POF 2017-2018** tem o mesmo desenho. Com as duas, a tela pode mostrar dois pontos,
comparáveis entre si.

## 3. O método, em uma frase (a que vai à tela)

> Para cada décimo de renda da POF, somamos o imposto que a família declara pagar (IR, INSS,
> IPTU, IPVA) e o imposto embutido no que ela compra (a alíquota média de cada produto nas
> contas nacionais do IBGE); a soma de cada tributo é ajustada para fechar com a arrecadação
> oficial do ano.

É o método de incidência estática do **Commitment to Equity (CEQ)**, de Lustig (2018), usado por
Ipea, Banco Mundial e Fazenda. Os pontos disputados (quem arca com o INSS do patrão e com o
imposto da empresa) não se escolhem por nós: viram faixa (seção 4.5).

## 4. Passo a passo (para quem implementar)

### 4.1 Quem é cada décimo

- A unidade é a **unidade de consumo** da POF, e a ordem é a **renda disponível por pessoa**
  (`RENDA_TOTAL`, menos as deduções), na definição do tradutor do IBGE
  (`Renda_disponível_dedução_micro`, no zip de tradutores).
- Os décimos são **de pessoas** (peso da família × moradores), cada um com 10 % da população.
- A renda não monetária (aluguel estimado, produção própria) entra na renda, como no IBGE. Dizer
  isso na nota.

### 4.2 Imposto direto (lido na POF)

| Bloco | De onde | Observação |
|---|---|---|
| IR da pessoa física | `V05021222` + `V8501` (parte de IR) + complemento − restituição | anualizar com `V9011` e `FATOR_ANUALIZACAO` |
| Previdência do trabalhador | `V05021212` + `V020904` | INSS e RPPS |
| Patrimônio | IPTU, ITR, ITBI, IPVA | despesas por código |
| IOF | 43300401 | pequeno; junto com "consumo" ou "outros" |

### 4.3 Imposto que o patrão paga sobre o salário (imputado)

- Para quem é **empregado com carteira ou servidor**, a contribuição patronal pela alíquota da
  lei, lida e posta em `leis.py`, com a linha em `leituras.py`. A POF não pergunta isso.
- Empresa do Simples paga diferente e a POF não diz qual é. Por isso o total é **ajustado** ao
  código 2200 da OCDE (ver 4.6), e não somado da alíquota cheia.
- **FGTS não é imposto**: fica fora.

### 4.4 Imposto do consumo (imputado)

1. **A alíquota de cada produto** vem da Tabela de Recursos e Usos do IBGE. Em nível 68 (128
   produtos), o ano mais novo no FTP é 2021:
   `Contas_Nacionais/Sistema_de_Contas_Nacionais/2021/tabelas_xls/tabelas_de_recursos_e_usos/nivel_68_2010_2021_xls.zip`.
   De 2022 e 2023 só há o nível 12 e o resumo. A alíquota é **(II + IPI + ICMS + outros
   impostos líquidos de subsídios) ÷ (oferta a preço de consumidor − exportação)**, porque a
   exportação não paga esses impostos.
2. **Tradutor POF → produto da TRU**: o arquivo `builder/src/sacibras/dados/pof_tru.py` liga cada
   código de item da POF (pelos primeiros dígitos do quadro e do grupo) a um dos 128 produtos. O
   IBGE não publica esse tradutor; fazemos nós. Item sem produto claro vai ao produto
   "comércio" (alíquota média) e conta num teste, que exige que esses itens fiquem abaixo de 5 %
   do gasto.
3. **Imposto embutido nos insumos** (PIS/Cofins cumulativo, ICMS sem crédito): na fase 1, entra
   só pelo ajuste ao total (4.6). Na fase 3, pelo modelo de preços de Leontief com a matriz
   insumo-produto 2015 (`Matriz_de_Insumo_Produto/2015/`, nível 67), dito na nota.
4. Gasto da família × alíquota do produto = imposto do consumo da família.

### 4.5 O que é disputado vira faixa

| Hipótese | Central | Faixa |
|---|---|---|
| INSS do patrão | o trabalhador arca (padrão CEQ) | fora da conta |
| IRPJ e CSLL | fora da conta central (a POF não vê o dono do capital) | rateado pela renda de capital da POF |
| Imposto nos insumos | só o ajuste ao total | Leontief (fase 3) |

A tela mostra a central e a faixa entre as hipóteses, além da faixa da amostra (90 %, pelos
pesos de replicação). A barra de erro vai como traço vertical em tinta neutra (regra de 14/11).

### 4.6 Fechar com o número oficial

- Cada bloco (renda da pessoa física, previdência, patrimônio, consumo) é multiplicado por um
  fator, para que a soma do país dê a arrecadação do mesmo ano na **OCDE Global Revenue
  Statistics**, que o painel já lê (`fontes/ocde_receita.py`). Os códigos são 1100, 2100, 2200,
  4100 + 4400 e 5000, este na parte que cabe às famílias (consumo das famílias ÷ demanda
  doméstica, da TRU).
- **O fator vai para o código e para o teste, não para a tela.** Se passar de 2 para um bloco
  (a POF subdeclara muito), o builder avisa. A POF costuma captar menos renda e menos IR no topo.
- A soma fecha por construção, e um teste confere.

### 4.7 O topo

A POF quase não vê o 1 % mais rico. A conta mostra o 10º décimo como a POF o vê e diz isso na
nota. **Não** se emenda o topo da Receita (centis) à POF na fase 1: as duas fontes não casam
pessoa a pessoa, e a emenda é escolha nossa, disputada. Ao lado, a tela aponta a tabela do IRPF
que já existe (`quem-paga-irpf`), em que o topo paga proporcionalmente menos IR por causa da
renda isenta.

### 4.8 Em % de quê

- **% da renda** é a medida principal. Ela exagera o peso embaixo: no 1º décimo o gasto passa
  da renda (renda que oscila, subdeclaração, poupança negativa). Na conta de 2009 do Ipea, foi
  daí que saiu o famoso "o pobre paga metade da renda".
- **% do gasto**, como variante ("Ver em"), resolve esse problema e quase sempre achata a curva.
- A tela mostra as duas, e a nota diz em uma frase por que diferem. É o ponto em que esta conta
  pode enganar, e ele precisa ficar à vista.

## 5. Conferências (código e docs, não a tela)

1. **Leitura dos microdados**: a renda e a despesa média por classe batem com as tabelas
   publicadas pelo IBGE em `Primeiros_Resultados/xlsx/` (Despesas e Rendimentos) a 0,5 %.
2. **Pesos de replicação**: o erro-padrão da despesa média bate com o publicado.
3. **POF 2017-18 contra o Ipea**: rodar o mesmo código na POF antiga e pôr lado a lado com o
   estudo do Ipea na mesma POF (tabela em `relatorios.CONFERENCIA_INCIDENCIA`, com a citação
   lida e a linha em `leituras.py`). A diferença vai para o docs, com o motivo.
4. **IR da POF contra a Receita**: o IR que a POF capta, somado, contra o IRPF arrecadado. Isso
   dá a ordem de grandeza da subdeclaração (fator de 4.6).

## 6. Na tela

**Dados › Impostos › Carga tributária e quem paga** (a parte já existe):

- **Gráfico novo "Imposto por décimo de renda"**: barras empilhadas por base (consumo, renda,
  previdência e folha, patrimônio), um grupo por décimo, em % da renda; variante "% do gasto";
  traço de erro no total; lista "Ano" com 2017-18 e 2024-25. A parte já está no teto de 3
  gráficos, então ele entra **no lugar de `imposto-lucro`**, que vai para trás de
  `carga-composicao` em `AGRUPAR`. A frase do gráfico, escrita pelo builder, compara o 1º com o
  10º décimo (ex.: "1º décimo: X % da renda; 10º: Y %"), sem adjetivo.
- **Cartão**: "Imposto do 1º contra o 10º décimo", em pontos de % da renda, no lugar de
  `imposto-lucro` (a parte está no teto de 4). Detalhe de até 60 letras.
- **Tabela** por décimo (renda média, imposto por base, total, faixa), atrás de `quem-paga-irpf`
  em `AGRUPAR`, com o rótulo "Todos os impostos".
- **Fonte**: "IBGE, POF 2024-2025 e Tabela de Recursos e Usos; OCDE, Global Revenue Statistics;
  cálculo próprio". Regras novas em `links.py` para o FTP da POF e o da TRU.
- **Nota** (duas frases): o método e a ressalva da 4.8 e da 4.7 juntas.
- **História da parte** (`historias.py`): a frase "Agora" ganha o 1º contra o 10º décimo.
- **Pergunta "Para onde vai o imposto, e quem paga?"**: a resposta já diz que o consumo "pesa
  mais em quem ganha menos". O bloco que hoje só tem o IRPF ganha este gráfico, e a afirmação
  passa a ter número. O degrau do texto: o que a conta mostra se afirma; o "quanto" depende das
  hipóteses e vai com a faixa.
- **Glossário**: "décimo de renda", "incidência", "regressivo" e "progressivo" (se faltarem).
- **Busca**: os sinônimos "quem paga mais imposto", "imposto dos pobres", "regressivo" e
  "carga por renda", e os termos em inglês, espanhol e francês em `OUTRAS_LINGUAS`.

## 7. Código e fases

**Os microdados não vão ao build.** São 145 MB e só mudam a cada POF. Um comando
`sacibras pof` (no PC ou na nuvem) baixa, lê e grava `builder/src/sacibras/dados/pof_decimos.json`
(~10 KB: gasto por produto da TRU, imposto direto e renda, por décimo, com as réplicas resumidas).
**Esse arquivo vai para o repositório**, como a malha dos estados (decisão A). O build lê o
arquivo, a TRU e a OCDE e faz o ajuste da 4.6 a cada rodada, então o ano da arrecadação anda
sozinho.

| Fase | O que | Tamanho |
|---|---|---|
| 1 | `sacibras pof` para 2024-25; imposto direto, consumo pela TRU, ajuste à OCDE; gráfico, cartão e tabela; conferências 1, 2 e 4 | o grosso |
| 2 | a mesma conta para 2017-18 (lista "Ano"); a conferência 3 contra o Ipea | pequeno, mesmo código |
| 3 | imposto nos insumos por Leontief (MIP 2015); IRPJ e CSLL na faixa | médio |
| depois | a reforma do consumo por décimo (IBS e CBS com *cashback*) | só com o "sim" do Caio: é cenário montado (regra dos simuladores) |

**Arquivos**: `fontes/ibge_pof.py` (leitura dos microdados de largura fixa e dos pesos),
`fontes/ibge_tru.py` (alíquota por produto), `dados/pof_tru.py` (tradutor),
`modelos/incidencia.py` (a conta, sem biblioteca de fora, como `modelos/estatistica.py`) e as
peças em `secoes/impostos.py`, em `_quem_paga`.

**Testes**: a soma fecha com a OCDE; os décimos têm 10 % das pessoas cada; o tradutor cobre pelo
menos 95 % do gasto; a faixa contém a central; e as conferências 1 e 2 dentro da tolerância.

## 8. Decisões do Caio

- **A. Arquivo derivado da POF no repositório** (`dados/pof_decimos.json`, ~10 KB), como a
  malha? Recomendo sim. Sem ele, o build baixaria 145 MB a cada rodada.
- **B. Dados ou Laboratório?** A conta fecha com o número oficial (regra de 15/11), mas as
  hipóteses de incidência são disputadas. Recomendo **Dados**, com "Cálculo próprio" e a faixa
  das hipóteses à vista. O Laboratório fica se o Caio preferir guardar ali o que depende de
  hipótese.
- **C. O cartão de `imposto-lucro` sai da vista** (vai para trás de outro gráfico) para dar lugar
  a este? É a troca "entra um, sai um" da regra do orçamento de atenção.
- **D. A fase 3 (Leontief) e a reforma por décimo**: fazer agora, depois ou não fazer.

## 9. O que foi feito (09/12/2026) e o que mudou do desenho

**Decisões**: A sim (o arquivo é `builder/src/sacibras/dados/incidencia.json`, 13 KB, gerado
por `sacibras pof`); B Dados, com "cálculo próprio"; C `imposto-lucro` atrás de
`carga-composicao`; D Leontief feito agora; a reforma por décimo **não**, espera o "sim".

**Mudanças do desenho**:

1. **Sem ajuste à OCDE (4.6).** O ajuste por bloco era a parte mais frágil: o código 2200 da
   OCDE inclui o governo como patrão (a POF capta 43 % dele) e o consumo da OCDE inclui o que
   as empresas pagam e não repassam. A conta fica como a POF a vê, e a OCDE vira **conferência**
   (`incidencia.conferir`, no JSON): em 2024, a POF capta 82 % do imposto do consumo, 97 % do
   IR e da previdência, 43 % da contribuição do patrão e 109 % do patrimônio (2017: 71, 85,
   33 e 71).
2. **Leontief já (fase 3).** Sem ele, metade do imposto da TRU, o que cai nos insumos, sumia.
   Modelo de preços pelas matrizes de produção, consumo intermediário e importação da própria
   TRU nível 68 (`ibge_tru.com_insumos`); conferido: 1.330 bi chegam à demanda final contra
   1.298 bi de imposto sobre produto.
3. **TRU de 2021 levada a 2023** pela razão do grupo no nível 12 (`ibge_tru.levar_a`), por
   causa da LC 194/2022 (ICMS menor em combustível, energia e telecomunicação). Limite: o corte
   dilui no grupo (gasolina de 22,2 % para 21,1 %, quando o corte foi maior). A POF 2017 usa
   a TRU de 2018.
4. **A faixa** junta a amostra (200 pesos de replicação, 5 % a 95 %) e o INSS do patrão de 0 a
   20 % (`leis.INSS_PATRONAL`). IRPJ e CSLL ficaram fora (a POF não vê o dono do capital).
5. **Conferência 3 (contra o Ipea) não feita**: os estudos foram citados de memória e não há
   leitura registrada. A leitura dos microdados bateu com o IBGE (consumo 2024-25: 6.302,79
   contra 6.302,76 publicados; 2017-18: renda 5.426,70 e consumo 3.764,52, iguais).

**Resultado, % da renda, do 1º ao 10º décimo**: 2024-25: 23,6; 19,2; 19,2; 19,4; 19,4; 19,9;
20,9; 21,6; 22,8; 21,4 (consumo de 19,3 para 6,7; renda e previdência de 1,0 para 9,9).
2017-18: 28,2; 24,0; 22,4; 21,8; 22,3; 21,4; 21,5; 22,2; 22,3; 20,8. Em % do gasto a curva
sobe (17 % embaixo, 43 % no topo): a diferença é a da 4.8.

**Em reais** (Caio, mesmo dia: *"também mostre o total arrecadado, ou uma estimativa do
total arrecadado de cada faixa"*): cada décimo leva o imposto em R$ bi por ano, por bloco, com
a faixa (as mesmas réplicas e o cenário sem o INSS do patrão), na lista "Ver" e em duas colunas
da tabela (R$ bi e fatia do total). É o que a POF capta, a preços da POF: soma R$ 1,93 tri em
2024-25, 77 % do que se arrecada nesses tributos (OCDE). Os 10 % mais ricos pagam 40 % do
imposto (R$ 774 bi; R$ 768 bi depois da restituição do IR, seção 10) e os 10 % mais pobres, 1,7 % (R$ 33 bi); em 2017-18, 41 % e 1,5 %. Não se
escala ao total arrecadado, pelo mesmo motivo do item 1.

**Na tela**: Impostos › Carga tributária e quem paga (cartão `imposto-decimos`, gráfico
`imposto-por-decimo` com "Ver" 2024-25 % da renda, % do gasto e 2017-18, tabela
`quem-paga-decimos`) e o bloco 2 da pergunta "Para onde vai o imposto, e quem paga?".

**Fica para depois** (no PROPOSTAS): a reforma por décimo; o topo da Receita emendado à POF;
o corte da LC 194 por produto, quando sair a TRU de 2023.

## 10. Imposto menos o que se recebe, e as faixas de salário mínimo (09/12/2026)

Pedido do Caio: *"sobrepor uma distribuição de pessoas por faixa de renda, e ver quem recebe mais
do governo [...] algum 'net' de impostos"*; depois, *"só um bloco novo"* na pergunta e *"faz da
nuvem"*.

**Avaliação da proposta antes de fazer** (o que mudou dela):

1. **A previdência vai dos dois lados.** A proposta punha como líquido principal "imposto −
   assistência − auxílios", com a contribuição do INSS dentro do imposto e a aposentadoria fora.
   É incoerente: cobra a contribuição e esquece o benefício que ela compra, e pesa contra quem
   é velho. O CEQ tem duas convenções coerentes: a aposentadoria como transferência (a
   contribuição é imposto) ou como salário adiado (saem as duas). A central é a primeira, a
   mesma do gráfico do imposto; a segunda vai na lista "Ver" ("previdência à parte"). O
   desconto `V8501` (IR e previdência juntos sobre 13º, férias e aposentadoria, uns R$ 75 por
   família e mês contra R$ 276 de previdência) fica no imposto nas duas: a POF não o separa.
2. **A ordem dos décimos não muda**: renda bruta por pessoa, com as transferências, a mesma do
   gráfico do imposto (a família fica no mesmo décimo nos dois). Ordenar pela renda antes das
   transferências, como o CEQ faz para a renda de mercado, poria os aposentados sem outra renda
   no 1º décimo e daria outro desenho; fica no PROPOSTAS.
3. **A restituição do IR** (código 509003; 55019 em 2017) entrava como rendimento e não abatia
   o IR (o desenho da 4.2 pedia isso). Agora abate: o imposto do 10º décimo foi de 21,4 % para
   21,2 % da renda em 2024-25 e de 20,8 % para 20,6 % em 2017-18; nos outros, até 0,1 pp.

**O que se recebe** (`ibge_pof.APOSENTADORIA`, `ASSISTENCIA`, `AUXILIOS`, pelos tradutores de
rendimento do IBGE): aposentadoria e pensão do INSS e dos regimes próprios; Bolsa Família, BPC,
auxílio-gás, Pé-de-Meia e outros programas; seguro-desemprego, defeso, abono, auxílio-doença,
salário-maternidade. Fora: previdência privada, aposentadoria de outro país, pensão alimentícia,
bolsa de estudo (não diz quem paga). **Conferência** contra a tabela 2.1.1 do IBGE (R$ por
família e mês, 2024-25): aposentadoria e pensão pública 1.056,21 contra 1.056,72 publicados;
assistência 202,66 contra 200,14 dos "programas sociais federais" (a nossa soma programas
estaduais e o Garantia-Safra).

**Faixas de salário mínimo**: renda por pessoa em mínimos de R$ 1.518 (2024-25) e R$ 954
(2017-18), os que o IBGE usa nas classes das tabelas publicadas ("Até R$ 3036" = 2 mínimos).

**Resultado, líquido em % da renda, do 1º ao 10º décimo** (acima de zero, paga mais do que
recebe): 2024-25: −4,3; −3,5; −1,1; +0,9; −1,0; +2,3; +5,8; +7,2; +10,2; +11,4. A faixa (amostra
e INSS do patrão) fica toda abaixo de zero nos dois primeiros e toda acima do 7º ao 10º; do 3º
ao 6º cruza o zero. Previdência à parte: −2,1 a +15,3. 2017-18: +5,5; +5,5; +3,4; +2,9; +4,9;
−0,1; +2,9; +4,9; +4,6; +5,4, quase plano: o 1º décimo recebia 15,5 % da renda em assistência,
contra 22,6 % em 2024-25. Por faixa (2024-25): até ½ mínimo, 10 % das pessoas, −4,4 %; ½ a 1,
24 %, −1,3 %; 1 a 2, 32 %, +1,9 %; acima de 10, 2 %, +11,5 %. Em reais, a POF capta R$ 1,25 tri
por ano de transferências (R$ 1,01 tri de aposentadoria e pensão) contra R$ 1,92 tri de imposto.

**Na tela**: Impostos › Carga tributária e quem paga, atrás de "Imposto por décimo" na lista
"Gráfico" ("Menos o que recebe", com "Ver": R$ bi, previdência à parte e 2017-18; e "Por salário
mínimo", com "Ver": R$ bi e pessoas em cada faixa, e a parte das pessoas no rótulo de cada
faixa), e a tabela `quem-recebe-decimos` atrás de "Todos os impostos" (décimos e faixas, das duas
POFs). Na pergunta "Para onde vai o imposto, e quem paga?", o bloco "E quem recebe mais" entrou
no lugar de "O topo da renda", que segue na outra pergunta que o usa (seis é o teto).
