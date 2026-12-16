# Próximos passos

**Leia no começo da sessão e atualize no fim** (Caio, 14/11/2026). Aqui fica só o que está em
aberto: o que foi feito sai (a história está no git), as ideias em espera ficam no
[PROPOSTAS](PROPOSTAS.md) e os limites conhecidos no [PLANO](PLANO.md#12-limites-conhecidos).

Última atualização: 16/12/2026 ("Equilibre o primário" em página própria, só com propostas que melhoram o primário e com explicações em palavras simples, ver abaixo; antes, 14/12/2026: "Equilibre o primário" com a trajetória atual, a projeção da IFI, contra a com as escolhas, no cartão e num gráfico da dívida, e o Focus como referência, ver abaixo; antes, 14/12/2026: "Equilibre o primário" com o resumo das escolhas para print, parâmetros ajustáveis, limites nos gastos obrigatórios e links para o que o site mostra, ver abaixo; antes, 14/12/2026: "Equilibre o primário" ao longo do tempo, de 2027 a 2035; antes, 13/12/2026: "Equilibre o primário de 2027"; antes, 12/12/2026: imagens publicáveis para perguntas, gráficos e tabelas e fim das caixas minimizadas em dois níveis, ver abaixo; antes, 09/12/2026: imposto menos o que se recebe, por décimo e por faixa de salário mínimo, ver abaixo; antes, 09/12/2026: imposto por décimo de renda, em % da renda e em reais, e quanto de juros se paga de fato, com a pergunta "Metade da receita vai para os juros?", ver abaixo; antes, 06/12/2026: pobreza, desigualdade e IDH em Brasil no mundo e a lista de métricas com o tema em destaque, ver abaixo; antes, 06/12/2026: histórias nas partes dos Dados e "Ver como" nas tabelas, ver abaixo; antes, 04/12/2026: releitura das elasticidades da dívida, nota do BC de 30/11 com dados de out: DBGG do dólar 0,07→0,08 e da Selic 0,48→0,49, próxima leitura até 04/01/2027; antes, 03/12/2026: o ICEI da CNI, Índice de Confiança do Empresário Industrial, em Atividade › Indicadores do mês, atrás de "Indústria, varejo e serviços" (Caio: *"Pode incluir o CNI com citação, sem problemas"*; a CNI não publica termo de uso, então sem CSV nem PNG; **falta o Caio olhar** a 390 e 1280 px e, se quiser, escrever à CNI pedindo o aval para o download); o PMI da S&P ficou de fora, sem licença lida, e as outras opções estão em [PROPOSTAS](PROPOSTAS.md#pmi-e-antecedentes-da-indústria-sessão-de-03122026); antes, 02/12/2026: os horários do build: o GitHub pulou a rodada de 9h40 e o PIB do 3º tri, −0,4 %, ficou fora do ar; agora são duas rodadas depois das 9h do IBGE, 9h17 e 10h37 de Brasília, mais a das 19h (Caio: *"não precisa de 4"*); antes, 01/12: a divulgação: uma página por pergunta para o Google e o X, o contador de visitas e o Sobre; o glossário ganhou a fórmula nos verbetes que o painel calcula: dez, mais o deflator do PIB, no balão e em `#glossario`, campos `formula` e `onde` em `glossario.py`; **falta o Caio olhar** a 390 e 1280 px; antes, 29/11: as emendas parlamentares: em Contas públicas › Receita e gasto, em Estados e a pergunta nova; as duas perguntas das estatais viraram uma; antes, o PNG da tabela sai a 1200 px com a letra ampliada e o rótulo quebrado em linhas, só com a nota curta; botão "Barras" nas tabelas só de número; agregado de outros dados — mediana, média, soma, fatia — não leva mais "cálculo próprio" na fonte; CSV, PNG e Copiar também nas tabelas, na ordem dos gráficos, `web/src/tabela-export.ts`; antes, a pergunta da tarifa zero; antes, a do Simples, com o MEI contra a OCDE; o limite de isenção do consumo contra a OCDE; o tema escuro; isenções e subsídios: por função, benefício, tributo e os subsídios diretos; antes, as estatais uma a uma e por dentro). A sessão da nuvem de 15/11 fez tudo o que dava para fazer de
fora do Brasil; uma segunda olhou todas as telas a 390 e 1280 px e a busca com 65 termos (o
que ficou está no [PROPOSTAS](PROPOSTAS.md), "Achados da revisão das telas"). Depois entrou a
Penn World Table (Demografia › Eficiência (PTF), com a PTF estendida até 2025 por conta nossa
com dados do IBGE, e oito métricas de produtividade em Brasil no mundo), e o dado privado
ficou sem CSV nem PNG, e na tela só se a licença deixar (a FGV saiu), com as licenças em
`licencas.py`. Outra sessão do mesmo dia fez o PIB trimestral por estado, as decomposições
(IPCA por grupo, PIB por componente, fatores da dívida e da desocupação, carrego do PIB), o
IBC-R dos quatro estados novos e a conferência contra os institutos estaduais; o Caio olhou e
mandou juntar (*"junte no main e pode fazer oq recomendar"*). Tudo no `main`. Depois, a pedido do Caio:
Produtividade e Eficiência (PTF) saíram de Demografia para Atividade (`secoes/produtividade.py`),
a PTF contra a dos EUA ficou só com o Brasil, os gráficos do PIB ficaram em pares lado a lado,
a tabela "PIB por componente" ganhou a lista de trimestre ou ano com os pontos que somam o PIB,
a dica dos gráficos usa a unidade curta e o "Quanto rendeu" abre com CDI e dólar e a pessoa
escolhe o resto. Em Estados, o mapa e o ranking ganharam a lista do período (trimestre, ano
ou mês) em treze métricas além do PIB; as que faltam estão no [PROPOSTAS](PROPOSTAS.md).

**16/12/2026, Equilibre o primário em página própria** (Caio: *"No sacibras, melhore um pouco a user interface para escolher as metas, e pode retirar as opções de gastos que vão aumentar ao invés de diminuir o déficit. Deixe uma sessão separada só para o simulador, e deixe mais intuitivo os textos, com explicações do que isso significa"*). O simulador saiu de O prometido e o que veio e virou a parte Laboratório › Equilibre o primário (`#laboratorio/equilibrio`); a parte antiga ganhou um "Veja também" para ela, e a busca aponta para lá. Saíram as cinco propostas que pioravam o resultado (reajuste do Bolsa Família, Pé-de-Meia, Desenrola 3.0, proibir as bets e canetas, Pix MEI e perdão a MEIs); ficam 28. A tela abre com o que é o primário e o déficit, segue em três passos (de onde partir, escolher, o que acontece), cada proposta é um cartão com o que ela é em palavras simples, se é "Mais imposto" ou "Menos gasto", quanto dura e a conta em "De onde vem o número"; cada grupo diz o que é; há filtro por tipo e um placar preso embaixo da tela com quantas propostas, quanto rendem em 2027 e quando o déficit acaba. Os textos da meta, do piso e da dívida que para de subir foram reescritos. O Focus do primário vai até 2035 (o texto antigo dizia uns 4 anos). **Falta o Caio olhar** a 390 e 1280 px e dizer se publica.

**14/12/2026 (noite), Trajetória atual x com as escolhas** (Caio: *"Mostre a estimativa da trajetória atual x com as escolhas pra comparar, após isso publique no site, acho que temos a trajetória esperada do focus, nao temos? Ou a nossa estimativa"*). A trajetória atual é a projeção da IFI (RAF nº 118, Governo Central, de 2027 a 2035), agora a partida padrão; o cartão do resumo virou uma tabela "Trajetória atual x Com as escolhas" (primário de 2027 e 2035, ano em que o déficit acaba, dívida em 2035 e quando ela para de subir) e há um gráfico novo da dívida bruta, as duas linhas e o Focus. O Focus do primário é do setor público consolidado, não só do Governo Central, então entra no gráfico no tempo como linha de referência (`focus_primario`), não como partida.

**14/12/2026 (noite), Resumo das escolhas** (Caio: *"No relatório final para o usuário mostra o resumo do que acontece com as escolhas dele para ele print e mostrar depois pra galera"*; *"Ordene do maior para o menor efeito, nao precisa mostrar todas as escolhas só as top x por exemplo"*). No fim do simulador, um cartão com o ano em que o déficit acaba, o primário de 2027 e de 2035, a dívida em 2035 e o ano em que para de subir, a linha com e sem as propostas e as cinco maiores escolhas pelo efeito em 2027 (as outras somadas numa linha), com PNG e Copiar. **Falta o Caio olhar** a 390 e 1280 px e dizer se publica.

**14/12/2026 (tarde), Equilibre o primário com parâmetros** (Caio: *"Poderia colocar mais parâmetros e não números prontos? Tipo, e se eu quiser reajuste pra baixo no bolsa família? Ou um corte maior no fundo eleitoral? [...] Link com oq temos também no site sobre os gastos, e não limite só os gastos discricionários, também veja oq acontece limitando alguns gastos obrigatórios"*). Nove propostas ganharam um controle deslizante (emendas, custeio, fundos Partidário e Eleitoral, CSLL dos bancos, salário mínimo, abono, reajuste dos servidores, benefícios tributários e Bolsa Família, que vai de −20 % a +30 %); fora do valor de partida o efeito é proporcional e cálculo próprio, e o nome exportado leva o valor. Grupo novo "Limitar gastos obrigatórios": INSS (R$ 1.218,7 bi), BPC (R$ 145,1 bi), folha da União (R$ 509,5 bi) e pisos de saúde e educação (R$ 411 bi), bases do PLOA 2027 no Raio-X da Câmara, de 0 a 3 % a menos a cada ano, somando. 19 propostas têm o link "No site:" para a peça que mostra aquele gasto. São 33 propostas. **Falta o Caio olhar** a 390 e 1280 px e dizer se publica.

**14/12/2026, Equilibre o primário ao longo do tempo** (Caio: *"Tem que ter um gráfico e propostas ao longo do tempo pra ver quando equilibraria o déficit. Bem como outras propostas [...] limitar o salário dos funcionários públicos ao teto constitucional sem benefícios? Veja outras ideias mais discutidas, de aumento de impostos e diminuição de gastos!"*; *"Não precisa equilibrar o primário já em 2027, pode ser ao longo do tempo"*). A caixa virou "Equilibre o primário": gráfico de 2027 a 2035 com o primário com as escolhas, sem elas (linha de base da IFI no RAF 113, Tabela 17, ou a do governo na PLDO) e o que para a dívida; o título diz em que ano o déficit acaba e a frase diz quando a dívida bruta para de subir. 29 propostas: a 1ª etapa do pacote (LC nº 239/2026, era o PLP 299), a 2ª etapa (PEC nº 26/2026 e PL nº 6.155/2026, 12 medidas, números do governo na nota da Consultoria do Senado, com a soma até 2030), teto constitucional sem penduricalhos (R$ 3 bi, Moretti na imprensa), previdência dos militares (R$ 2 bi, Agência Câmara), mais 10 % dos benefícios tributários (cálculo próprio). Cada proposta diz quanto dura ("todo ano", "só em 2027", "de 2027 a 2030", "cresce todo ano"). Depois de 2027 o efeito é cálculo próprio. **Falta o Caio olhar** a 390 e 1280 px e dizer se publica; conferir o IOF dos títulos (só a imprensa) e reler quando a IFI estimar a 2ª etapa; o que ficou de fora está no [PROPOSTAS](PROPOSTAS.md#equilibre-o-primário-ao-longo-do-tempo-o-que-ficou-de-fora-14122026).

**13/12/2026, Equilibre o primário de 2027** (Caio: *"colocar uma simulação pra balancear o primário, onde a pessoa escolhe algumas propostas e isso afeta o déficit [...] Mta coisa a gente teria que estimar, mas seria legal ter pelo menos algumas propostas"*). Em Laboratório › O prometido e o que veio, antes do simulador da dívida: parte do primário efetivo do Governo Central no PLOA 2027 (R$ 18,6 bi) ou da projeção da IFI (−R$ 86,1 bi); 15 propostas em três grupos (o pacote do governo, PLP 299/2026, com os números da IFI no RAF 118; outras em debate, com conta própria; e o que foi anunciado depois do projeto e piora o resultado); o resultado contra a meta de R$ 73,2 bi com o desconto de R$ 64,8 bi de precatórios, contra o piso e contra os 2,2 % do PIB que estabilizam a dívida; e a dívida em 2035 se as propostas permanentes valessem todo ano (conta do simulador da LDO). PNG e Copiar com a régua e a lista. Dados em `relatorios.PROPOSTAS_2027`, leituras em `leituras.py` (reler o RAF todo mês e o Anexo V do PLOA do PC). **Falta o Caio olhar** a 390 e 1280 px e dizer se publica; o que ficou de fora está no [PROPOSTAS](PROPOSTAS.md#equilibre-o-primário-de-2027-o-que-ficou-de-fora-13122026).

**12/12/2026, imagens publicáveis (perguntas, gráficos e tabelas) e fim das caixas minimizadas duas vezes** (Caio: *"deixar os gráficos/tabelas e dados mais apresentáveis mantendo o padrão do site [...] só de eu copiar a imagem do site"* e *"às vezes tem coisas minimizada duas vezes sem necessidade, elimine isso"*). **Perguntas**: botões "Copiar imagem" e "Baixar PNG" ao lado de Compartilhar / Postar no X (`web/src/pergunta-imagem.ts`), gerando cartão-resumo 1800 px com tema, título, resposta direta, até 3 cartões de números-chave, lista numerada dos pontos principais e rodapé com endereço da pergunta. **Gráficos e PNG (`web/src/grafico.ts`)**: `pngDaFigura` agora inclui o traço verde da marca, a `manchete` (conclusão numérica do gráfico), nota curta (até 220 letras), borda discreta e limpeza de `;` órfão nas URLs da fonte; corrigida a cor da legenda da linha `total` em empilhados (`corDaSerie` compartilhada); rótulo direto do último valor em gráficos com 2 a 4 séries (com afastamento vertical automático) e totais no topo de barras empilhadas categóricas positivas. **Tabelas (`web/src/tabela-export.ts`, `web/src/main.ts`, `web/src/tabela-barras.ts`)**: destaque em verde para linhas de Brasil/Total tanto na tela (`tr.brasil`) quanto no PNG, alternância sutil de linhas, nota até 220 letras no PNG e unidade visível acima das barras quando há uma coluna só. **Sem duplo recolhimento**: tabelas dentro de explicações de perguntas, dentro de estatais estaduais e quando são a única tabela da parte agora renderizam abertas em `article.tabela-aberta` (em vez de um segundo `<details>` fechado); o simulador da LDO também já abre na parte dele. Verificado no build (`tsc` + `vite`) e visualmente a 1280 e 390 px, sem overflow e sem erro de console; **falta o Caio olhar** e commitar/publicar.

**09/12/2026, imposto menos o que se recebe** (Caio: *"ver também quem recebe mais do
governo? [...] 'net' de impostos"*, *"só um bloco novo"*, *"faz da nuvem"*). Em Impostos › Carga
tributária e quem paga, atrás de "Imposto pago" (lista "Gráfico"): "Menos o que recebe" (o
imposto para cima, aposentadoria, Bolsa Família e BPC, e seguro-desemprego e auxílios para
baixo, o líquido como linha, com a faixa) e "Por salário mínimo" (as mesmas contas em sete faixas
de renda por pessoa, com a parte da população no rótulo e na lista "Ver"); a tabela
`quem-recebe-decimos` atrás de "Todos os impostos". Em 2024-25, o 1º décimo recebe 4,3 % da renda
a mais do que paga e o 10º paga 11,4 % a mais; em 2017-18 era quase plano (+5,5 e +5,4). A
previdência vai dos dois lados (contribuição e aposentadoria); "previdência à parte" na lista.
A restituição do IR passou a abater o IR (10º décimo: 21,4 → 21,2 %). Bloco "E quem recebe mais"
na pergunta do imposto, no lugar de "O topo da renda" (que segue em outra pergunta). Detalhe e
conferência em [PROPOSTA-IMPOSTO-POR-RENDA](PROPOSTA-IMPOSTO-POR-RENDA.md), seção 10. **Três
correções no site que valem para todo gráfico**: (1) num gráfico com lista "Gráfico" e lista
"Ver" juntas, trocar o "Ver" apagava a lista "Gráfico" (`alternativas.ts`, `variantes.ts`; a
lista agora mora no cartão e passa para o redesenho); (2) no empilhado, o traço da faixa vai
por cima das barras (`grafico.ts`); (3) sem fichas, a série guarda na lista "Ver" a cor da
primeira opção (`variantes.ts`), em vez de herdar a cor da série que saiu. Olhado a 390 e
1280 px (gráficos, as listas "Ver", a dica, a tabela e o bloco da pergunta), sem erro no
console e nada fora do quadro; **falta o Caio olhar**.

**09/12/2026, imposto por décimo de renda** (Caio: *"Pode seguir seu plano e
recomendações"*). Em Impostos › Carga tributária e quem paga e no bloco "Quem paga mais" da
pergunta do imposto: cartão, gráfico empilhado por base com a faixa e tabela, da POF 2024-25
e 2017-18 com a TRU do IBGE (impostos nos insumos por Leontief), cálculo próprio. Os 10 % mais
pobres pagam 23,6 % da renda; os 10 % mais ricos, 21,2 % (21,4 antes de a restituição do IR abater o IR); o meio, 19 a 23 %. Em % do gasto a
curva sobe. Saíram do desenho o ajuste à OCDE (virou conferência) e entrou o Leontief já
(motivos em [PROPOSTA-IMPOSTO-POR-RENDA](PROPOSTA-IMPOSTO-POR-RENDA.md), seção 9).
Depois, a pedido do Caio, o imposto em reais de cada décimo (lista "Ver" e
colunas da tabela): os 10 % mais ricos pagam 40 % do imposto, R$ 768 bi por ano, e os 10 % mais
pobres, 1,7 %, R$ 33 bi (o que a POF capta: 77 % da arrecadação desses tributos).
`imposto-lucro` foi para trás de "Composição". Dados: `sacibras pof` gera
`dados/incidencia.json` (no repositório); rodar de novo só com POF ou TRU nova. Olhado a 390
e 1280 px; **falta o Caio olhar** e decidir a reforma por décimo (no PROPOSTAS).

**09/12/2026, quanto de juros se paga de fato** (Caio: *"eles acham que quase metade da receita
vai pra pagamento de juros, mas quase tudo é rolado [...] adicione uma pergunta na tela
explicando direito essa confusão"*). Três números, todos em Riscos › Custo, rolagem e crises:
**acumulados** (juros por competência do BC, SGS 4606, sobre a receita líquida: 41 % em
mai/2026, 44 % em out/2026), **pagos no ano** (juros **mais correção** do orçamento da dívida
federal, `fontes/tesouro_execucao_divida.py`: 32 %, R$ 771 bi em 12 meses até mai/2026) e
**com que dinheiro** (a execução por fonte de recursos: 90 % com títulos novos em 2025, 56 % em
2020, quando o lucro do BC pagou parte; o superávit primário do Governo Central cobriu 0 % em
todos os anos desde 2019, menos 2022, 8 %). **A tabela `juros-pagos-ano`, um período por vez** (Caio: *"menos infos ou mais
separação de informações. Pode escolher período na cópia, deixe mais publicável"*): a lista
"Período" (2015 a 2025 e os 12 meses até mai/2026) troca o que a tabela mostra, e o PNG, o CSV e
o "Copiar" saem com o período aberto. Duas colunas (R$ bilhões e % da receita) e quatro blocos:
o que rendeu (competência), o que se pagou (juros, correção, total), de onde veio o dinheiro
(títulos novos, só em ano fechado; resultado primário, negativo é déficit) e a rolagem. Saíram as
linhas de "% do pago" e a de "cobertura pelo superávit": o primário não é parcela do pago, e
mostrar o déficit diz o mesmo sem inventar uma conta. Pergunta nova **"Metade da receita vai para os
juros?"** (`juros-receita`), em Governo: dívida e gasto, que passou a ter teto de sete (Caio:
*"O melhor é deixar no governo, dívida e gasto. Adicionar mesmo"*). **Correção do dia**: a primeira versão de hoje mostrava só a linha "juros" do
orçamento (17 %), mas a fronteira entre juros e correção é convenção contábil e mudou em 2024:
até 2023 o cupom da NTN-B ia inteiro para juros; de 2024, parte dele vai para a correção (fev/2024:
20,4 de juros e 25,4 de correção, contra 45,1 de cupom calculado do estoque por título). A
correção é o IPCA da NTN-B e a Selic da LFT: juro de verdade, e por isso o pago é a soma
(`riscos.pagos_no_mes`, de 2014, quando a correção passa a vir separada). **Sem estimativa** do
meio-tempo: o orçamento é semestral (vai a mai/2026) e nenhum método testado errou menos que
repetir o último dado (PROPOSTAS, "Juros pagos: estimativa, testada e fora"). **A fonte 1400**
("pagamento da dívida pública mobiliária federal", R$ 59 bi de correção paga em 2025) fica fora
dos títulos novos: o mais provável é o lucro do Banco Central (o nome repete a Lei 13.820/2019,
que manda esse dinheiro "exclusivamente" para a dívida, e ela aparece em 2023, quando some a
fonte 52 "resultado do Banco Central"); a alternativa é superávit de fundos vinculado à dívida.
Não achei o ementário oficial das fontes de 2023 para fechar. Testes e build de
Riscos e Contas públicas rodados; **falta o Caio olhar** a pergunta e a tabela (8 colunas) a 390
e 1280 px.

**06/12/2026, pobreza até 2026 em Brasil no mundo** (Caio: *"Opção 1) e 4), Nowcast entra na
tela"*). A pobreza extrema e a de US$ 8,30 passaram da tabela dos WDI (só anos de pesquisa, o
Brasil até 2023) para a API da Plataforma de Pobreza do Banco Mundial (`fontes/banco_mundial_pip.py`,
`fill_gaps=true`, edição 20260922): 194 países até 2026, cada número marcado como pesquisa,
**projeção** (interpolada ou extrapolada das pesquisas com as contas nacionais) ou **nowcast**
(`MetricaMundo.estimativas`). Na tela (`mundo.ts`): "(projeção)" e "(nowcast)" no nome do país no
ranking e na dica, itálico na tabela e tracejado no gráfico a partir do trecho final de
estimativa de cada país. **Sem o Brasil por fonte nacional** (Caio: *"pode tirar o Brasil, PNAD contínua do brasil no
mundo, vamos manter as fontes lá mesmo"*): a linha do Ipea que entrou no mesmo dia saiu; a PNAD
fica em Trabalho e renda (em 2024, 26,6 % do Ipea contra 20,6 % do Banco Mundial abaixo de
US$ 8,30, por método de renda e deflator). **A Argentina** (Caio: *"não tá puxando"*): o PIP só
tem o nível urbano para ela (a pesquisa cobre as cidades) e o filtro "só nacional" a descartava;
agora vale o nacional e, sem ele, o urbano (`banco_mundial_pip.ler`), dito na descrição. Ela
ainda não tem serviço da dívida (o BIS não cobre) nem juro de 10 anos. Gini e renda do topo seguem nos anos de pesquisa (WDI). Olhado a
390 e 1280 px (a Argentina adicionada no 1280); **falta o Caio olhar** a decisão: em 2026 quase todo país é nowcast, então o
ranking abre com "(nowcast)" em quase todas as linhas (se incomodar, abrir em 2024, o último ano
com pesquisa).

**06/12/2026, pobreza, desigualdade e IDH em Brasil no mundo** (Caio: *"tem como adicionar
métricas de pobreza e IDH ou desigualdade no brasil no mundo?"*). Seis métricas, com todos os
países ao abrir um grupo: **IDH** e **IDH ajustado à desigualdade** (PNUD, edição 2026, CC BY 3.0
IGO lida em 06/12, `fontes/pnud.py`, `licencas.PNUD`; 191 países), **Gini**, **pobreza extrema**
(US$ 3,00/dia), **pobreza a US$ 8,30/dia** e **renda dos 10 % mais ricos** (Banco Mundial,
Poverty and Inequality Platform; 112 países). Brasil no último ano: IDH 0,798 (2025), Gini
51,5, pobreza extrema 3,8 % e 23,3 % a US$ 8,30 (2023). Dois temas novos na lista ("Pobreza e
desigualdade", "Desenvolvimento humano"; `web/src/mundo.ts`) e o verbete IDH. **Limites**: o
dado do Banco Mundial vem de pesquisa de domicílio, então o ano mais novo fica ralo e o corte
de `sem_anos_vazios` tira 2024 do Gini e da renda do topo (a pobreza já vai pelo PIP, acima); renda e consumo se misturam no Gini entre países, e a descrição diz. O PNUD
recalcula a série a cada edição: trocar `pnud.EDICAO` e reler (prazo em `leituras.py`).
**Lista de métricas** (Caio: *"deixe o tema de outra cor ou em destaque [...] as linhas não
podem recuar se tiver uma quebra"*): sem `optgroup` (o navegador recuava só a primeira linha das
opções); o título do tema é uma opção desabilitada, azul, em negrito e com fundo
(`option.escolha-tema`, `pontos.ts`), e as opções ficam sem recuo. Vale para toda lista com
`grupo`. **Falta o Caio olhar** a lista no celular (o popup nativo do Android pode ignorar a
cor ou o fundo; o negrito e o fim do recuo valem em qualquer navegador) e as seis métricas a
390 e 1280 px; da nuvem só rodei o builder (seção `mundo`) e o build do site, sem abrir a tela.

**06/12/2026, histórias nos Dados e outras formas de ver as tabelas** (Caio: *"vamos contar
histórias também na apresentação de dados [...] deixe automático pro texto refletir oq o dado
mostra, mas textos curtos"* e *"tem mtas tabelas, se puder mandar agentes criarem outras formas
de visualizar"*). **Histórias**: as 40 partes dos nove assuntos abrem com três frases (Por que
olhar, Agora, O que isso faz; `historias.py`), as duas últimas escritas dos cartões a cada
build e escolhidas pelo dado (o IPCA acima do teto dá uma frase, dentro da meta outra). O
recorde é medido só na miniatura do cartão (5 a 10 anos), por isso diz "o maior em pelo menos
N anos". **Tabelas**: lista "Ver como" no rodapé (`tabela-vistas.ts`), que abre na primeira
vista que cabe: **Mapa** (7 tabelas por estado), **Evolução** (18 com colunas de período;
linhas, inclinação ou pequenos múltiplos; os ciclos da Selic ficam de fora, são episódios
separados) e **Barras** (ranking por coluna, ~90 tabelas, negativo para a esquerda, Brasil e
Total em destaque). Cada vista tem PNG próprio. Sobram como tabela só as de texto, as de menos
de 3 linhas e as que misturam unidades. **Falta o Caio olhar**: o tom das frases de efeito
(sobretudo servidores, esferas e desigualdade, onde o texto diz "disputado" ou "estes dados
não separam"); se a tabela deve mesmo abrir na vista e não nos números (`vista="tabela"` volta
uma tabela ao jeito antigo); a Evolução de `demografia-estados` a 390 px (28 quadrinhos, longa)
e a de `estatais-lucro` (a Petrobras achata as outras).

**01/12/2026, pronto para divulgar** (Caio: *"Faça 1), 2), 3) deixe super simples, falando
sobre mim e que o projeto é uma iniciativa para trazer mais transparência ao debate público"*;
divulgação pelo X). **Uma página por pergunta** (`web/scripts/paginas.mjs`, plugin no fim do
`vite build`): `pergunta/<id>/` com título, descrição, `canonical` e a resposta já no HTML, e a
imagem do cartão com a pergunta (`og/<id>.png`, feita no Chromium; o Actions instala o
Playwright e, se falhar, fica o `og.png` geral); quem abre cai em `#pergunta/<id>` sem
recarregar. Mais `sitemap.xml` e `robots.txt`. Cada pergunta ganhou "Compartilhar" e "Postar
no X", com o link da página dela (`web/src/sobre.ts`). **Contador de visitas**: GoatCounter,
sem cookie, cada troca de tela conta (`web/src/visitas.ts`, código `sacibras`). **Sobre o
site** (`#sobre`, no menu em Consulta, no rodapé e na busca): a iniciativa, quem faz, como
funciona e onde avisar de erro (o X e as issues do GitHub). **Falta o Caio**: (1) criar a conta em
goatcounter.com com o código `sacibras` (antes que outro pegue; sem ela nada é contado);
(2) o contato é o X (@LadislauCaio) e as issues do GitHub, sem e-mail por
enquanto (Caio, 01/12/2026); (3) o Google Search Console:
cadastrar o site e mandar o `sitemap.xml` à mão (no `github.io` o `robots.txt` não vale, só
na raiz de um domínio); (4) o domínio próprio (muda `ENDERECO` em `web/vite.config.ts` e
`anterior.SITE`).

**26/11/2026, a pergunta "Quanto custaria o ônibus de graça?"** (Caio: *"há uma discussão
sobre deixar os ônibus ou trens gratuitos de finais de semana, ou todos os dias [...] meça
antes de propor"*, depois *"coloque oq dá pra mostrar, o resto deixe nos propostas"*). Mede
a conta de hoje em São Paulo. **Ônibus da prefeitura (2025)**: o passageiro paga R$ 5,1 bi e a
prefeitura, R$ 7,1 bi; de graça todo dia, pelo menos R$ 12,3 bi; só aos sábados (o domingo já é
de graça), uns R$ 0,5 bi. **Metrô e CPTM**: R$ 2,0 bi do passageiro contra R$ 3,1 bi que o
estado já paga (o custeio dele entra nos balanços como receita: a conta o tira). **Cidades
com tarifa zero** (Caucaia, São Caetano, Paranaguá, Vargem Grande Paulista, Luziânia): de 1 %
a 4 % da receita da prefeitura em 2024; em SP, só o subsídio já é 6,8 %. Peças em Impostos ›
Isenções e subsídios (gráfico `tarifa-sp`, com `tarifa-trilhos` atrás, e as tabelas
`tarifa-zero-sp`, `tarifa-sp-quem-paga` e `tarifa-zero-cidades`), tudo lido à mão em
`relatorios.TARIFA_*` com prazo em `leituras.py` (`secoes/tarifa_zero.py`). Tema "Governo:
dívida e gasto" ficou cheio (seis). **Mudança de regra pequena**: explicação de pergunta pode
ser só uma tabela (`perguntas.montar`), porque quem paga o ônibus e as cidades não são série
no tempo. O que falta (a passagem das linhas concedidas e da EMTU, o Domingão em reais, Maricá
e Balneário, as cidades no tempo pelo builder) está no [PROPOSTAS](PROPOSTAS.md), "Tarifa
zero". **Falta o Caio olhar** o lugar (Impostos, por falta de vaga em Contas públicas) e a
pergunta sem números no topo (as partes estão no teto de cartões).
**26/11/2026, a pergunta "Quanto custa o Simples, e vale manter?"** (Caio: *"Temos uma
discussão de quanto custa o simples, se vale a pena ou não manter, pode adicionar nas
perguntas? Podemos responder?"*). Responde a metade que os dados medem: o custo. O Simples e o
MEI deixaram de pagar R$ 118 bi de imposto federal em 2023 (22 % de todo o gasto tributário,
perto de 1 % do PIB), e o orçamento de 2026 prevê R$ 146 bi; 26,4 mi de optantes, 17,9 mi
deles MEI. O "vale a pena" fica em aberto, dito na tela: ninguém publica com regularidade o
que o regime traz em emprego e formalização (o que daria para buscar está no
[PROPOSTAS](PROPOSTAS.md), "O Simples"). **Novidade lida na lei**: a LC 238, de 21/10/2026,
sobe o teto do MEI de R$ 81 mil para R$ 110 mil em 2027 e R$ 140 mil a partir de 2028, e
perdoa o que o MEI devia à União até 13/10/2026 (`leis.SIMPLES_REGRAS`, com a LC 123).
Peças novas em Impostos › Isenções e subsídios: cartões `simples-custo` e `simples-optantes`, o
gráfico `simples-custo` atrás do gasto tributário (em R$, % do PIB e % do gasto tributário,
com o previsto de cada PLOA) e as tabelas `simples-ano` e `simples-regras`. Fontes: o DGT da
Receita (agora lido também por linha: o Simples soma os seis tributos da aba Q XXVI e fecha
com a Q X) e as Estatísticas do Simples Nacional (`fontes/receita_simples.py`, um
formulário ASP.NET; se recusar o Actions, fica o número anterior). **Tema novo**: Governo
estava cheio (seis), e os Impostos viraram tema próprio, com "Para onde vai o imposto" e esta;
Governo passou a "Governo: dívida e gasto". **Depois, o MEI contra a OCDE** (Caio: *"inclua
esse detalhe da comparação com o MEI e a diferença do simples"*): a tabela "Isenção lá fora"
ganhou o MEI (R$ 81 mil, US$ 33 mil PPC; R$ 140 mil em 2028, US$ 57 mil) ao lado do
nanoempreendedor e da mediana de 31 países (US$ 54 mil), e a nota diz que o teto do Simples
(US$ 2 mi PPC) não entra porque o regime cobra menos, não isenta. A explicação "Para quem, e lá
fora" da pergunta usa essa tabela (a das regras ficou só em Impostos), e a conclusão diz que,
para o MEI, o limite é parecido com o de fora e a disputa está na faixa de cima. O cartão
`simples-optantes` mora em Reforma do consumo (Isenções e subsídios ficou com quatro cartões depois
dos subsídios). **Falta o Caio olhar** o tema novo e o tom da conclusão.
**26/11/2026, as estatais dos estados** (Caio: *"Podemos incluir as empresas estaduais
também?"*). Em Contas públicas › Estatais, atrás de "O caixa da União" (lista "Gráfico" ›
"Estaduais"): dividendos aos estados contra subvenção e reforço de capital, 2021 a 2024, e três
tabelas (ano a ano, por estado, as dez que mais lucram e as dez que mais custam). Quinta
explicação na pergunta "As estatais dão lucro ou prejuízo aos cofres públicos?", e a resposta
cita as estaduais (**texto fixo**: reler quando sair o ano de 2025). Fonte: Raio-X das empresas
dos Estados, do Tesouro (`fontes/tesouro_estaduais.py`, CSV do repositório oficial
`tesouro/empresas-estados`; edição nova entra sozinha, e em 26/11 a de 2025 era a mais nova). Em
2024: 298 empresas, os estados receberam R$ 5,3 bi e puseram R$ 23,7 bi. É o que cada estado
declarou ao Siconfi; o Tesouro não garante. Olhado a 390 px; **falta o Caio olhar**.
**E a ficha de cada uma** (Caio: *"podemos pegar o histórico mas pulando se tiver um erro muito
óbvio"*): caixa "Uma estatal estadual por dentro", 298 empresas, 2021 a 2024
(`secoes/estatais_estaduais_fichas.py`; arquivo `estatais-estaduais.json`, ~2,5 MB, lido só
quando a caixa abre; `#fiscal/ee-<id>`, e a busca acha pelo nome). A empresa é casada entre os
anos pela semelhança do nome (272 têm os quatro anos). Ficam em branco: patrimônio ou folha em
outra unidade, ano que destoa dos dois vizinhos, folha abaixo de R$ 15 mil por empregado no ano e
a Cemig de 2021 e 2022 (57 empregados e folha só da controladora). São 33 empresas com algum
número em branco. **Os agregados por estado não foram limpos**: repetem o que o Tesouro publica,
e a nota da tabela anual avisa que 2021 e 2022 contam em dobro subsidiárias da Cemig. Olhado a
390 e 1280 px; **falta o Caio olhar**.
**E o ranking em gráfico** (Caio: *"dá pra ver o ranking [...]?"* e *"sim, ponha"*): atrás de
"O caixa da União", "Estaduais: quem lucra e quem custa", as três de cada lado em 2024, ano a
ano, com a lista "Ver". Os nomes curtos da legenda estão em `estatais_estaduais_fichas.APELIDOS`;
empresa nova nos extremos aparece com o nome declarado. Olhado a 390 px.

**26/11/2026, a isenção do consumo contra a OCDE** (Caio: *"Sim, monte"*; *"vai no main ao
terminar"*). Em Impostos › Reforma do consumo, atrás de "Ano a ano" (lista "Tabela"), "Isenção lá
fora": o limite do nanoempreendedor (R$ 40,5 mil em 2026, R$ 70 mil em 2028; LC 214, art. 26)
contra o limite geral do IVA de 31 países da OCDE (Consumption Tax Trends 2024, tabela 2.A.5), em
dólar de mesmo poder de compra. O Brasil fica abaixo da mediana (US$ 16,5 mil contra 54 mil). A
pergunta do Simples entrou depois no `main` e usa esta tabela, agora com o MEI (ver acima).
**Falta o Caio olhar** a tabela.

**26/11/2026, o gasto tributário por função** (Caio: *"Tem como colocar quanto de subsídio ou
isenção fiscal o governo paga pras empresas e separar por setor?"*; *"Siga sua sugestão, aprovo"*).
Em Impostos › O que não entra, atrás de "Os maiores" (lista "Tabela"): "Por função", "Por
benefício" (três maiores de cada uma das seis maiores funções) e "Por tributo", do mesmo DGT da
Receita (abas Q V, Q III e Q VI; `receita_gastos.ler_funcoes`, `ler_beneficios`, `ler_tributos`).
Em 2023: Comércio e Serviço R$ 115 bi (Simples 98), Saúde 81, Agricultura 78, Indústria 63. **A
Receita não publica por setor de atividade (CNAE) nem por empresa** (sigilo fiscal): "função" é o
objetivo do benefício, e a nota diz isso e que inclui pessoas físicas; o IRPF vem à parte na
tabela por tributo. Só tabelas, porque o esquema não tem gráfico de barras por categoria.
**E os subsídios diretos** (Caio: *"Entra os subsídios diretos também, procure as fontes"*):
a fonte é o Orçamento de Subsídios da União do Planejamento (`fontes/osu.py`, XLSX achado na
página, edição mais nova sozinha). A parte "O que não entra" virou **"Isenções e subsídios"**:
cartão "Subsídios da União" (R$ 710 bi, 5,6 % do PIB em 2025; 80 % são isenções), o gráfico
empilhado por tipo atrás do das isenções ("Todos os subsídios") e as tabelas "Por área" (2025:
regional 32,8, habitação 32,4, trabalho 27,1, agro 18,3 R$ bi), "Do Orçamento" e "Crédito", por
programa. **A área é agrupamento nosso pelo nome do programa** (`osu.AREAS`; a nota diz; agrupar não é cálculo próprio, então a fonte não leva o rótulo).
Os tributários de 2024 e 2025 são projeção da Receita; o subsídio inclui famílias (FIES, Minha
Casa, tarifa social), e a nota diz isso. O `_juntar` aceita rótulo `graficos:<id>` quando o
mesmo id é de gráfico e tabela. **Falta o Caio olhar** as telas (a nuvem não abriu o site).
**E o Proagro e o crédito rural** (Caio: *"Inclua o proagro e crédito rural. Não é cálculo
próprio, só o agrupamento é próprio"*): atrás da lista de gráficos de "Isenções e subsídios",
"Proagro" (o que o Tesouro paga, 12 meses a preços de hoje; linha 4.3.15.2 da aba 1.2 do RTN,
`tesouro_rtn.LINHAS_PROAGRO`) e "Crédito rural" (concedido com recursos direcionados, empilhado
em taxa regulada e de mercado; quatro séries do SGS, 20701, 20689, 20700 e 20688, conferidas em
26/11) e a tabela "Proagro e crédito rural, ano a ano" (atrás de "Subsídios por área"). Em 2025:
Proagro R$ 5,0 bi (9,4 em 2023); crédito rural R$ 308 bi, 55 % com taxa regulada (79 % em
2018). O Proagro **não está no OSU** e fica fora da tabela por área (bases diferentes), o que a
nota diz. Os números são oficiais e o agrupamento por área não leva rótulo de cálculo próprio (Caio: *"Se for agrupamento nao é cálculo próprio"*). O crédito
rural por programa (Pronaf etc.) ficou no [PROPOSTAS](PROPOSTAS.md): o SICOR é lento da nuvem.
Ficou também lá o benefício por empresa.

**26/11/2026, tema escuro** (Caio: *"Adicione a opção de tema escuro"*). Lista "Tema" no menu
(Automático, Claro, Escuro), `web/src/tema.ts`; as cores fixas do CSS viraram variáveis e o
bloco `[data-tema="escuro"]` em `estilo.css` troca os valores. Trocar recarrega a página.
Da nuvem só vi o menu e o fundo (sem dados): **falta olhar gráficos, mapa, tabelas, alertas e
simuladores a 390 e 1280 px no escuro**, e **passar as seis cores de série do escuro no
validador de paleta** (o CLAUDE.md pede ao trocar cor; valores em `--serie-1` a `--serie-6`).

**25/11/2026, a pergunta "Vale manter as estatais?"** (Caio: *"Bem provocativo mesmo,
mostrando os dados que podem sustentar uma conclusão ou outra, pode avaliar vc pelos dados, eu
acho que não"*). Em Governo (o tema ficou com seis, o teto). A régua é o juro médio da dívida
bruta (dezembro de cada ano): a peça nova `estatais-retorno` (gráfico atrás de "O caixa da
União", lista "Gráfico", e tabela das 27 não dependentes) põe o retorno sobre o patrimônio
contra ele. Em 2025 (juro de 12,7 %): 11 das 27 acima, uns 60 % do patrimônio; BB e Caixa
abaixo; a Petrobras ficou abaixo em 2024. A resposta: "Não todas, e talvez nem a maioria";
a conclusão diz que manter as 44 não se sustenta e que vender as grandes depende do preço,
que estes dados não medem. **Os números da resposta são fixos no texto** (11 de 27, R$ 8,5 bi
dos Correios): reler quando sair a edição de 2027 da Sest. **Depois, o que daria aplicar no
lugar** (Caio: *"Compare com oq poderia ser investido ao invés delas"*): `estatais-alternativas`
(gráfico "Ou aplicar no lugar" e tabela atrás da do retorno, e uma explicação nova na
pergunta). R$ 100 de 2021 a 2025: R$ 260 nas não dependentes somadas (R$ 199 sem a
Petrobras), R$ 168 no CDI, R$ 166 abatendo dívida, R$ 146 no Tesouro IPCA+, R$ 135 a
inflação. **Em 26/11, sem média** (Caio: *"Oq dá pra colocar é uma avaliação por estatal
[...] top 3 prejuízos na ênfase, top 3 lucros também [...] a média não faz sentido"*): saíram
as linhas das não dependentes somadas e "sem a Petrobras"; entrou `estatais-ranking`
(gráfico "Quem lucra e quem custa", com a lista "Ver": os dois lados, só lucros, só
prejuízos, e a tabela ano a ano com a soma), que abre a pergunta. Medida: lucro ou prejuízo
do ano, e nas dependentes menos a subvenção (que entra como receita delas). Em 2025:
Petrobras 110,6, BNDES 25,6, BB 17,8; Ebserh −13,8, Correios −8,5, Embrapa −4,8 (R$ bi). A
explicação "Contra: os Correios" foi para dentro da primeira. **E por dentro** (Caio: *"Ver quais foram os maiores custos
dela [...] queremos responder completamente a pergunta"*): a planilha da Sest traz a
demonstração do valor adicionado (DVA) de cada uma; `fontes/sest.py` passou a ler receitas,
valor recebido, insumos, despesas financeiras, retenções e juros e aluguéis (2025 vem em R$ mil
e com os custos negativos: corrigido). Fecha a menos de 2 % em 215 de 225 linhas; o resto vai
em "Outros". Entraram: na ficha de cada estatal, o gráfico "Para onde vai o dinheiro"
(empilhado) e o bloco da tabela; em Estatais e na pergunta, `estatais-custos` (o peso de cada
custo nas seis em destaque, lista "Custo", e a tabela de 2025). Em 2025, a folha levou 81 % dos
recursos nos Correios (54 % em 2024), 75 % na Embrapa e 72 % na Ebserh; 6 % na Petrobras, 4 %
no BNDES e 9 % no BB. O que a Sest não abre está no PROPOSTAS ("Estatais por dentro"). Réguas diferentes (lucro
contábil contra preço de mercado), dito na nota; sem bolsa (B3 fora). Os Tesouros são os de
"Quanto rendeu" (`mercados.carteira_rolada`), começando em dez/2019. Olhado a 390 e 1280 px;
**falta o Caio olhar**.

**25/11/2026, uma estatal por dentro** (Caio: *"Na aba das estatais, abra por estatal um
dashboard com informações mais relevantes, principalmente histórico de performance, receita ou
prejuízo e outras métricas relevantes para analisar empresas"*). Em Contas públicas › Estatais,
a caixa "Uma estatal por dentro": lista das 44 estatais de controle direto, por setor (abre na
Petrobras; `#fiscal/e-<id>` abre outra, e a busca acha cada uma pelo nome). Cada ficha: quatro
números (lucro ou prejuízo com a posição entre as 44, receita, retorno sobre o patrimônio ou,
nas dependentes, a subvenção, e o saldo com a União), o gráfico de receita e lucro com outros
seis atrás da lista (margem e retorno, balanço, com a União, empregados, gasto por empregado,
investimento) e a tabela de todos os anos. **Fonte**: a planilha do Anexo I do Relatório
Agregado da Sest (`fontes/sest.py`), baixada no build; o endereço se acha na página do
relatório (o nome muda a cada edição). Cada peça leva dois links (Caio: *"Lembra de linkar por onde vc pegar os dados"*): a página do relatório e a planilha; o que cita página do relatório leva o PDF (`links.py`, abertos em 25/11). **Na edição de junho/2027**, o build avisa e é preciso trocar `sest.RESERVA` e `sest.PDF`. **Só 2021 a 2025**, anual: é o que a planilha traz.
Duas armadilhas da edição de 2026, tratadas no código: o pessoal e os impostos de 2025 vêm em
R$ mil (corrigido sozinho pela mediana contra 2024) e a remuneração média de 2024–2025 vem
vazia (fora). As fichas vão num arquivo à parte (`estatais.json`, ~545 KB, lido só quando a
parte abre). Olhado a 390 e 1280 px; **falta o Caio olhar**. Mais história e números
trimestrais: [PROPOSTAS](PROPOSTAS.md), "Estatais por dentro".

**25/11/2026, a B3 saiu do site** (Caio: *"não queremos correr esse risco, então retire
qualquer que for informações da B3"*). Saíram: o Ibovespa (cartões, gráficos, a tabela de
variações, o "descontada a inflação" e o "em dólares"), o Ibovespa do "Quanto rendeu R$ 100",
os dois alertas da bolsa em Riscos (volatilidade e queda, eram dois dos 22 fora do painel) e
a linha dele nos testes de estresse, e todo o código da B3 (`b3_indices.py`,
`b3_derivativos.py`, `SB_B3`, a curva de DI e os futuros). Mercados ficou com o dólar, o euro
e o "Quanto rendeu" (a parte "Dólar e bolsa" virou "Câmbio e aplicações"). `licencas.B3` tem
`mostra=False`. Olhado em Mercados e em Riscos; **falta olhar o site inteiro no próximo build**.

**25/11/2026, texto curto em todo o site** (Caio: *"Aplique a regra de diminuir e resumir os
textos em todo o site"*). Todas as seções do builder, as perguntas, o painel de alerta
(`alertas.py`, uma frase por campo) e os textos fixos do `web/src`: notas de três a treze
frases ficaram em até duas (o método e a ressalva), títulos, subtítulos e legendas mais curtos,
respostas das perguntas em até duas frases e conclusões em até três. O detalhe que saiu da
tela foi para comentário no código, perto da peça. Ficaram as ressalvas que as regras pedem
("conta nossa", "não é o que a Selic causou", "compara médias", as faixas). O build agora
avisa **"nota longa"** (mais de duas frases ou 240 letras) em gráfico, variante e tabela
(`construir.textos_longos`). **Falta o Caio olhar** as telas: da nuvem não abri o site.
**No mesmo dia, o rótulo de cálculo próprio conferido peça por peça** (Caio: *"tem alguns
gráficos que tá como 'conta nossa' mas talvez não seja realmente"*; depois: *"Pode substituir
oq pudermos obter número oficial. 'Conta nossa' substitui por 'Cálculo próprio', e se só a soma
é nossa não precisa falar que é nosso"*). O rótulo na tela é **"cálculo próprio"** (a busca casa
também "conta nossa"; "estimativa nossa" fica no Laboratório e nas perguntas). Passaram a número
oficial: o PIB por habitante (IBGE, SIDRA 6784; cálculo próprio só no ano que o IBGE ainda não
publicou), o IPCA de 12 meses em "Desocupação mais inflação" (SGS 13522), as reservas em meses
de importação de Brasil no mundo (Banco Mundial, FI.RES.TOTL.MO; o FMI com a conta fica de
reserva), a parte da carga sobre bens e serviços (OCDE, unidade PT_OTR_SECTOR; a divisão fica
de reserva), o cartão da dívida que o Focus espera ("mercado") e a alíquota cheia do Comitê
Gestor. **Soma, diferença e agrupamento não levam rótulo**: desocupação mais inflação, a soma das alíquotas
da reforma, o saldo das estatais, as vagas do Caged em 12 meses e os cartões de 12 meses que só
somam meses (balança, dividendos, resultado das estatais, crédito imobiliário, FPE e FPM). Nos
gráficos do Focus no Laboratório e na expectativa contra a meta, a fonte diz que só o erro
médio ou a meta do prazo é cálculo próprio; a tabela da LDO 2027 passou a dizê-lo na coluna do
primário que estabiliza pelo Focus. O SGS 20704 é o imobiliário inteiro (o BC o classifica
como direcionado); o catálogo diz isso agora. Onde o órgão publica e o builder não lê, a peça é oficial com o link para a página do
número (reservatórios: painel do ONS; vagas do Caged: MTE; saldo das estatais: Sest; regras
em `links.py`), e o aviso na nota onde o número pode diferir do publicado (o aporte das estatais,
que a p. 86 do relatório dá maior; o Caged contra o saldo do MTE). **A conferir do PC**: "Só do PC", abaixo. **As estatais se atualizam sozinhas** (Caio: *"se for atualizar no
próximo ano esses PDFs com números, pode botar o builder pra ler o mais atualizado?"*): o
builder abre a página da transparência da Sest, pega a planilha do anexo I de edição mais alta
(o ano está no nome do arquivo) e refaz a conta, a lista das subvenções e o lucro das maiores
(`fontes/sest.py`); a edição 2026 dá os mesmos números que estavam escritos à mão, que ficam de
reserva em `relatorios.py`. Os outros números lidos em PDF (`relatorios.py`, `leis.py`) seguem
com prazo de releitura em `leituras.py`: cada um pede ver se a fonte tem planilha ou série. O que ficou está no [PROPOSTAS](PROPOSTAS.md), "Rótulo de cálculo próprio".

**25/11/2026, o builder lê sozinho a edição mais nova do que antes se lia em PDF** (Caio:
*"se for atualizar no próximo ano esses PDFs com números, pode botar o builder pra ler o mais
atualizado?"* e *"Pode fazer"*). Onde a fonte publica planilha, CSV ou API junto do PDF, o
builder acha a edição mais nova e lê; se falhar, usa os números à mão, que ficam de reserva
em `relatorios.py` e `leis.py`:
- Estatais: planilha do anexo I da Sest (`fontes/sest.py`).
- Aposentadoria média e teto do INSS: Boletim Estatístico da Previdência (`fontes/beps.py`;
  pula o mês do 13º).
- Teste de estresse dos bancos: anexo do Relatório de Estabilidade Financeira
  (`fontes/bcb_ref.py`; na edição de out/2026 fica o texto, 3,5 %, porque a planilha dá 3,38).
- Nota de crédito: CSV do Tesouro (`fontes/tesouro_notas.py`; acrescenta os atos depois de
  25/06/2026; o histórico antigo do CSV é sujo e fica o lido à mão).
- Avaliação bimestral do primário e receita prevista: quadros de apoio do MPO
  (`fontes/avaliacao_bimestral.py`). **O painel passou ao 5º bimestre**: resultado esperado
  de −89,3 bi, desconto de 77,0 bi, −12,3 bi depois do desconto. **Na virada do ano** (1º
  bimestre de 2027, março) o build avisa que a planilha é de outro ano e fica na reserva:
  trocar `META_PRIMARIA_2026` e `ANO_DA_RECEITA_PREVISTA`.
- CBS de referência: o `sacibras tramitacao` olha a API do TCU e põe na issue `tramitação`
  acórdão novo da alíquota; o número que vale segue a resolução do Senado.
- Boxes dos modelos do BC (efeito da Selic, faixas, repasse): números das planilhas anexas
  no lugar dos lidos no traço (diferenças de 0,01); saem uma vez só.
- PIB trimestral dos estados: `scripts/conferir_pib_estados.py` baixa sozinho RS, PR, BA e
  ES (MG só com `--mg`, do PC; PR às vezes pede verificação de robô). Com quatro estados, em
  25/11: 1,24 pp de diferença média; o número da tela (cinco estados, 15/11) não mudou.
Ficam à mão, só em PDF: elasticidades da dívida (o quadro é imagem), RRF e Propag (RMGH de
out/2026 conferido), anexos do PLDO, recuperado da dívida ativa e a alíquota do Comitê Gestor.

**25/11/2026, o endereço exato de cada fonte** (Caio: *"Em todas as fontes, coloque o site de
onde estamos tirando a informação, o site exato"*). As regras moram em `links.py` (SGS e SIDRA
ganham um endereço por código; as instituições, a página dos dados), vão para `fontes.json` e
o site (`web/src/fontes.ts`) põe os links no rodapé de gráfico, tabela, mapa e ranking, e o
endereço por extenso no PNG, no CSV e na dica do cartão. Fonte sem regra cai na página geral da
instituição (IBGE, Banco Central, Tesouro) ou fica sem link: `links.sem_endereco`. Cada código de série (SGS, SIDRA) é link no próprio texto; instituição ganha o nome
linkado depois do texto, e o endereço vai na dica. Olhado a 390 e 1280 px em Inflação e
Atividade (sem estouro). **Falta**: abrir os endereços das regras do PC (só os SGS/SIDRA vêm das próprias chamadas do builder; os das
instituições foram escritos de cabeça e não foram abertos daqui).

**25/11/2026, troca suave nas listas dos gráficos** (Caio: *"quando clico num drop down [...]
as vezes muda do outro lado os gráficos, e o drop down muda um pouco de posição [...] deixe mais
smooth"*). Nas listas "Gráfico", "Tabela", "Ver em" e "Métrica" (`alternativas.ts`,
`variantes.ts`), a caixa guarda a maior altura que a peça já teve (a linha da grade e o gráfico
vizinho não pulam), a cabeça do gráfico com lista de métrica não encolhe (o menu fica no lugar) e
a peça nova entra com um fade de 0,28 s (`trocarSuave` em `pecas.ts`; sem animação para quem
pede menos movimento). O build passa, **mas da nuvem não abri o site (sem os dados): falta o
Caio olhar a 390 e 1280 px**. As outras listas (Estados, Mundo, Retornos) não mudaram.

**25/11/2026, o projeto da LDO 2027 no Laboratório** (Caio: *"tem como ver se isso vai
estabilizar a dívida [...]?"* e *"Pode já colocar, dizendo que ainda não virou lei [...] a
gente vai ter que monitorar se algo muda até a sanção"*). **O projeto não foi aprovado**: em
25/11 o PLN nº 2/2026 estava na CMO (relatório preliminar aprovado em 11/11, 1.504 emendas até
24/11). Entrou em Laboratório › O prometido e o que veio: o cartão da meta de 2027 (0,50 % do
PIB; "estabilizar pediria 2,2 %", do próprio anexo), o gráfico da dívida bruta do projeto contra
o Focus (atrás de "A dívida que o mercado esperava", lista "Gráfico") e a tabela de 2027 a 2030
(meta, primário antes dos descontos, dívida e PIB do governo e do Focus). Números em
`relatorios.PLDO_2027`, lidos no Senado. **Para monitorar**: `sacibras tramitacao`
(`tramitacao.py`) olha a matéria no Senado todo dia útil no workflow "Prazos de releitura" e
abre a issue `tramitação` quando a situação muda ou sai informe novo. A cada aviso: ler o
parecer ou o autógrafo, conferir a meta e os anexos e atualizar o que foi visto em
`tramitacao.py`. **Sancionada a lei**: a meta de 2027 vai para `leis.METAS_DAS_LDOS` e
`META_PRIMARIA_2027`, a peça deixa de dizer "projeto" e o projeto sai de `tramitacao.PROJETOS`.
No mesmo dia entrou a **conta nossa da dívida** (Caio: *"podemos trazer um cenário mais
realista do que a estimativa do governo aqui"* e *"veja oq é melhor [...] depois vai pro
main"*), no mesmo gráfico e na tabela "A dívida bruta, cenário a cenário": a identidade da
dívida (`modelos/ajuste.py`, "a dívida por cenário") refaz a linha do governo com uma sobra
de 0,6 pp por ano e repete a sensibilidade do Tesouro (Anexo V, tabela 13) a até 0,3 pp;
depois troca uma hipótese por vez pelas do Focus e roda as metas do projeto com o erro que as
LDOs já tiveram (0,6 pp; faixa de 0,1 a 1,2), com crescimento e juro do Focus. Em 25/11: o
governo vê 84,1 % do PIB em 2035, o Focus 103,0 %, a conta 100,0 % (de 94,9 a 105,0 %); da
diferença de 18,9 pp entre o Focus e o governo, 8,8 vêm do primário, 7,6 do crescimento e 2,5
do juro. **Depois de 2030** o Focus não colhe PIB nem Selic, mas colhe primário e dívida até
2035: o crescimento fica na última mediana e o juro é o que fecha a conta com a dívida do
próprio Focus. Testado e fora: manter a diferença de 2030 entre a Selic do Focus e a do
governo levava a dívida a 112 % em 2035, 9 pp acima do que o Focus espera.
E o **simulador da LDO** (Caio: *"deixe um simulador pra pessoa ir mudando os números e
vendo como isso afeta a meta"*), na mesma parte, guardado atrás do título "Simule a dívida
com as metas da LDO 2027": três controles contra o projeto (crescimento, juro, primário),
três botões (projeto, médias do Focus, Focus com o erro da história) e três respostas (a
dívida em 2035, o ano em que para de subir e de quanto a meta teria de ser para a dívida
voltar ao nível de 2026), mais a faixa do erro das metas. Os controles somam o mesmo tanto
em todos os anos, então o botão do Focus chega a 102,3 %, não aos 103,0 % do Focus.
A lista "Simular até" (Caio: *"deixe a pessoa escolher até quando quer ir"*) vai de 2030 a
2060; depois de 2036, o último ano do projeto, repete as hipóteses dele, e as linhas do
governo e do Focus param onde eles publicam.
**Texto curto virou regra** (Caio, 25/11: *"Diminua os textos [...] só informações
relevantes"*; está no CLAUDE.md): as peças da LDO e o simulador foram encurtados; o resto
do site, na sessão seguinte (abaixo).
**O primário que estabiliza, conciliado** (Caio: *"Temos uma diferença mto grande, entre 4,7%
do PIB e 2,2% [...] as pessoas ficarão confusas"*): a tabela "Primário que estabiliza a
dívida: de hoje ao que o governo supõe" (`secoes/estabiliza.py`) vai de um ao outro, em Riscos
› A dívida se sustenta? e no Laboratório: 4,7 % com o juro e o PIB de hoje; −2,5 do juro
(13,0 % → 9,8 %); −0,5 do PIB em reais; +0,5 de emissões que não são déficit; 2,2 % do
governo para 2027; e 3,6 % pelo Focus. O cartão de Riscos diz "com o juro e o PIB de hoje" e
o da LDO traz os dois números. **O 2,2 % do governo** é o primário do ano mais o quanto a
dívida sobe (Anexo IV.3, gráfico 2, lido na imagem: `relatorios.PLDO_2027_REQUERIDO`);
refeito com a tabela do anexo bate em todos os anos menos 2027 (2,4). A sobra de 0,6 pp da
nossa conta é isso: emissões que o governo projeta e a fórmula de livro não tem.
**Riscos continua na fórmula de livro**: testei trocar pelo método do governo (primário mais
a alta da dívida) e o "resto" foi de −3,8 a +4,5 pp do PIB por ano desde 2007, sem sinal
fixo (−0,1 em set/2026); o governo é que o supõe fixo em +0,6.
Olhada a 390 e 1280 px; **falta o Caio olhar**.

**24/11/2026, o site parou de atualizar** (Caio: *"faça com que o sacibras atualize todo dia
[...] como o site era atualizado antes"*): desde 20/11 as cinco rodadas agendadas do Actions
terminaram *canceladas*, porque o passo "Gerar os JSONs" passou dos 20 min do job e o site nunca
chegou a ser montado (o no ar é o de 20/11). `build-deploy.yml` agora tem `timeout-minutes: 60`
e as duas rodadas (9h40 e 19h) seguem de **segunda a sexta** (Caio, 25/11/2026: *"deixa só
se segunda a sexta mesmo"*). Vale olhar o tempo do
primeiro build: se passar de uns 40 min, o build pede corte ou paralelismo (Riscos, Estados e
Mundo são as seções lentas).

**20/11/2026, indicadores clássicos** (Caio: *"veja se dá pra colocar, se não ficar muito
poluído, gráficos ou variações de gráficos com as métricas que temos, alguns indicadores que
economistas usam"*; e depois: *"Pode incluir os outros também de média confiança, faça tudo e
pode deploy"*). Dez gráficos novos, no `main`; nove ficam atrás de uma lista (nenhuma tela
ganhou peça à vista, fora Inflação › Outros índices, que tinha um gráfico só). Olhados a 390
e 1280 px com dados reais; **falta o Caio olhar**:
- **Juros › Curva**, lista "Gráfico" › "Inclinação no tempo": o prefixado de 3 anos menos a
  Selic, mês a mês desde 2011 (`juros.inclinacao_no_tempo`). Abaixo de zero, curva invertida.
- **Inflação › Outros índices e o Focus**: a inflação esperada para os 12 meses seguintes
  (Focus, a suavizada) contra o centro da meta do mesmo período (`inflacao.grafico_expectativa`;
  a meta de cada ano vem da série 13521 do SGS, a mesma do painel de alerta).
- **Trabalho › Renda**, lista da massa › "Emprego ou salário": a variação da massa de
  rendimento em 12 meses repartida entre mais gente ocupada e o rendimento de cada um
  (`decomposicoes.massa_por_fator`; conta nossa, fecha com a massa do IBGE).
- **Atividade › PIB**, lista › "Por habitante, ano a ano": o crescimento do PIB e o mesmo
  descontada a população (`atividade.pib_por_habitante`).
- **Trabalho › Desemprego**: atrás da desocupação, "Somada à inflação" (o índice de miséria
  de Okun, com o nome "Desocupação mais inflação"); atrás de "Por que mudou", "Contra o PIB
  (Okun)" e "Contra a inflação (Phillips)", um ponto por ano desde 2013, com a correlação
  dita em palavras. O gráfico de pontos ganhou o destaque, os nomes da legenda e o rótulo em
  todos os pontos como opção (`Dispersao` no `schema.py`, `web/src/dispersao.ts`).
- **Longo prazo › Produtividade**, lista › "Contra o rendimento": o rendimento real e o PIB
  por ocupado, os dois com 100 em 2012 (`produtividade.rendimento_e_produto`).
- **Contas públicas › Receita e gasto**, lista › "Crescimento real da despesa": a despesa
  total do Governo Central em 12 meses, acima da inflação, contra a faixa de 0,6 % a 2,5 % do
  arcabouço (`leis.FAIXA_DA_DESPESA`, LC 200/2023 lida no Senado, com prazo em `leituras.py`).
  **É a despesa total, não a sujeita ao limite**, e a nota diz isso.
Verbetes novos no glossário (inclinação da curva, expectativas desancoradas, curva de
Phillips, lei de Okun, arcabouço fiscal) e sinônimos na busca. Nenhum entrou em pergunta, mas
cada um responde a uma: a expectativa, "A inflação está sob controle?"; a massa por fator,
Okun e Phillips, "O emprego está bom mesmo?"; a inclinação e o Ibovespa real, "O que o mercado
espera do Brasil?"; o PIB por habitante e o rendimento contra o produto, "Por que o Brasil
cresce pouco?" e "Quem ficou com o crescimento?"; a despesa real, "Onde dá para cortar
gasto?". Trocar um gráfico de lá por um destes é decisão do Caio. Da nuvem, o build completo
não terminou em dez minutos (Riscos, Estados e Mundo são lentos daqui): as seções tocadas
foram geradas uma a uma; conferir o primeiro build do Actions.

**20/11/2026**, a pedido do Caio (*"quando copiar imagem ou PNG, coloque algum indicativo que seja do sacibras para dar os créditos"*): toda imagem de gráfico (PNG e Copiar, `pngDaFigura` em `grafico.ts`) fecha com uma linha de crédito: o losango, "sacibras", "painel da economia brasileira" e o endereço do site (o endereço do GitHub Pages, de `ENDERECO` em `vite.config.ts`). Testada com um gráfico de exemplo; falta olhar o mapa, os rankings, a pirâmide e o painel de alerta.

**19/11/2026**, a pedido do Caio: as perguntas ficam recolhidas (no menu, "Perguntas" abre no toque e sozinho dentro de uma pergunta; no pé da pergunta, "Outras perguntas") e a vista aberta do painel de alerta sai como imagem (PNG e Copiar, `desenhoDosAlertas` em `alertas.ts`, nas quatro vistas). **Falta olhar a 390 e 1280 px com o site rodando** (a nuvem não abre as fontes para montar os dados).

**19/11/2026, servidores e estatais** (Caio: *"inclua a distribuição dos gastos por
servidores públicos (quem fica com mais) e compare o rendimento e benefícios dos servidores
com o setor privado, adicione uma pergunta de quanto as estatais dão lucro ou prejuízo aos
cofres públicos"*), no `main`:
- **Contas públicas › Servidores públicos** (`secoes/servidores.py`): a folha por esfera e
  contra os outros países (FMI: 11,1 % do PIB na ativa, contra 8,6 % na mediana dos
  emergentes; estados e municípios ficam com 81 % da folha da ativa), por tipo na União
  (RTN: 43 % da folha vai a aposentados e pensionistas), por poder (Siconfi; e a remuneração
  média lida na avaliação atuarial do PLDO 2027: Legislativo R$ 18,5 mil, Ministério Público
  R$ 16,7 mil, Judiciário R$ 15,0 mil, Executivo R$ 13,4 mil), o rendimento contra o setor
  privado (PNAD: estatutário R$ 6.825, privado com carteira R$ 3.403) e a aposentadoria
  contra a do INSS (R$ 13,3 mil contra R$ 2,1 mil, com os dois tetos).
- **Contas públicas › Estatais** (`secoes/estatais.py`): dividendos por empresa (RTN), a
  conta do ano (Sest: em 2025, R$ 45,8 bi de dividendos menos R$ 32,6 bi de subvenção e
  aporte, saldo de R$ 13,1 bi, o menor desde 2021), quem recebe a subvenção, o lucro dos
  maiores e o primário das estatais (BC: déficit de R$ 7,3 bi nas federais em 12 meses).
- **As perguntas por tema** (Caio: *"é bom ter uma sessão própria ou organizar melhor as
  perguntas dentro dos temas"*): quatro temas (`perguntas.TEMAS`), na entrada, no menu e no
  pé de cada pergunta; o teto de nove no total deu lugar a seis por tema.
- **Duas perguntas novas** (doze agora, com a da crise): "Servidor público ganha
  mais que quem trabalha no setor privado?" e "As estatais dão lucro ou prejuízo aos cofres
  públicos?"; e a explicação "A folha dos servidores" em "Onde dá para cortar gasto?".
- **Para caber no teto de cinco partes**: "Meta fiscal" entrou em "Primário, juros e meta"
  (o gráfico do primário mês a mês saiu da tela) e "Receita e despesa da União" juntou-se a
  "Onde está o gasto", agora "Receita e gasto" (saiu o cartão da obrigatória em % do PIB).
  Os endereços `#fiscal/meta` e `#fiscal/receita-despesa` redirecionam (`PARTES_ANTIGAS` em
  `main.ts`).

**16/11/2026**, no `main`: a entrada virou perguntas (Caio: *"o gancho vai ser problemas e
perguntas [...] mostrar o dado que responde uma pergunta ou problema"*). Feito: o "Saiu por
último" (o número contra o Focus, `saiu.py`); as oito perguntas (`perguntas.py`,
`#pergunta/<id>`), cada uma com resposta, números e explicações com o gráfico dos Dados; a
entrada sem os quatro gráficos e com os assuntos só pelo nome; o menu em Perguntas e Dados;
as perguntas na busca; o painel de alerta de 39 para 17 (`alertas.NO_PAINEL`). A "Minha
inflação" foi para o finjabs (M174 de lá). O plano inteiro está no
[PLANO-FASE-2](PLANO-FASE-2.md).

Depois, no mesmo dia, a pedido do Caio: as respostas tomam posição onde o dado sustenta e
dizem o que fica em aberto, e cada pergunta fecha com "Juntando as peças"; a tabela do
primário que estabiliza a dívida com outros juros e crescimentos (Riscos › A dívida se
sustenta?, e na pergunta da dívida); o investimento e a poupança do Brasil contra a América
Latina, os emergentes e os avançados (FMI; Atividade › Investimento e poupança, e nas
perguntas do juro e do crescimento); e "o método do Jabs" saiu das fontes e notas.

Por último, o corte dos Dados pelo orçamento de atenção: as partes foram de 64 para 49
(nenhum assunto com mais de 5; nenhuma parte com mais de 4 números e 3 gráficos), os
cartões de 158 para 141 e os gráficos de 144 para 113. O que saiu da tela continua sendo
calculado (volta pondo o id numa parte): em Atividade, a confiança do consumidor, o PIB em
linhas pela oferta e pela demanda e a demanda privada em gráfico; em Trabalho, desalento e
procura longa; em Demografia, a projeção da ONU, a mortalidade infantil e os idosos em
gráfico; em Pobreza, a parte da fome virou "Pobreza e fome" e saíram lenha, aluguel, a
razão 10/40 e seis outros; em Juros, o juro real entrou em "Selic e juro real"; em Setor
externo, seis partes viraram três; em Impostos, seis viraram quatro; em Riscos, seis
viraram cinco e saíram a bolsa, os swaps, a dívida externa líquida, os atrasos do crédito,
os reservatórios e a tabela de governança.

E, a pedido do Caio (*"faça 1 e 2 já"*): **nove assuntos no lugar de treze**
(`secoes/juntos.py`: Trabalho e renda com a pobreza, Juros e crédito, Exterior e mercados,
Longo prazo com a demografia, a produtividade e a escola; as Previsões no Laboratório; os
endereços antigos redirecionam) e **a frase do que cada gráfico mostra hoje**
(`manchetes.py`, em 68 dos 100 gráficos). Os totais nos Dados: 42 partes, 125 cartões e
100 gráficos (eram 64, 158 e 144 de manhã). Saiu da tela na junção, e volta pondo o id
numa parte: o saneamento e a moradia, a fome em cartões, o Bolsa Família, a renda por sexo
e cor em cartões, os imóveis (concessões e taxa em gráfico), a curva de juro real e a
implícita a termo, a mortalidade infantil e os nascimentos.

Em Brasil no mundo, "Duas métricas" desenha com qualquer número de países e, quando não há
nenhum, diz por quê (a carga tributária da OCDE vai até 2024; em 2025 não há país) e leva
ao ano mais novo com as duas. Falta fazer o mesmo em Estados › Duas métricas.

O gráfico de duas métricas (Brasil no mundo, Estados e o de Impostos) agora sai como
imagem, em "PNG" ou "Copiar" (Caio, 16/11/2026: *"deixe exportar como imagem as duas
métricas ao mesmo tempo também"*), com o título, os eixos, quem ficou fora do desenho e a
fonte escritos nela (`botoesDaImagem` em `grafico.ts`). O "Copiar" vale para todos os
gráficos e só aparece onde o navegador copia imagem; dado privado continua sem nenhum dos
dois. Em 17/11 (*"veja se os outros gráficos podem/tem essa facilidade"*) ganharam os dois
botões também o mapa e o ranking de Estados, o ranking de Brasil no mundo e a pirâmide
etária (o ranking e a pirâmide são HTML na tela; para a imagem, são redesenhados no canvas:
`desenhoDoRanking` em `pontos.ts`, `desenhoDaPiramide` em `piramide.ts`). Ficam sem imagem,
por não serem gráfico: o painel de alerta, o "Saiu por último" e as tabelas (estas têm o CSV).

**17/11/2026** (Caio: *"Faça 1) laboratório que faltou e tem como separar as despesas das
obrigatórias? [...] comparar com outros países"*):
- **O Laboratório, leva 1** (`secoes/laboratorio.py`, `modelos/estatistica.py`): juro
  neutro por três métodos (Focus de três anos, juro real a termo de 5 a 10 anos dos títulos
  IPCA+, média de dez anos do juro real esperado), hiato por HP e Hamilton, regra de Taylor
  com a faixa das seis combinações, estudo de evento do Copom (167 reuniões desde 2006),
  teste de Bohn (até 2013 o primário reagia à dívida; depois, não se distingue de zero) e
  o PIB por habitante desde 1950 contra os EUA, com a decomposição por década.
- **Onde está o gasto** (Contas públicas, `secoes/gasto.py`): obrigatória e discricionária
  (RTN; ~10 % da despesa federal é discricionária) e a despesa por função do governo geral
  contra a mediana dos emergentes, da América Latina e dos avançados (COFOG do FMI).
- **Pergunta nova**: "Onde dá para cortar gasto?" (nove perguntas agora).

**19/11/2026** (Caio: *"nos impostos, dá pra separar oq é receita da união e dos Estados
e outros? E ver onde cada Estado e outros está gastando com a receita?"*):
- **Impostos › União, estados e municípios** (`impostos._esferas`): quanto cada esfera
  arrecada (OCDE; a União com o INSS fica com ~71 %), o repasse geral da União (FPE, FPM;
  4,7 % do PIB em 2024) e a tabela "Para onde vai a despesa de cada esfera" (FMI, COFOG por
  esfera: `fmi_cofog.por_esfera`, até 2024). O gráfico "Quem arrecada", que estava fora da
  tela, voltou nela. A pergunta "Para onde vai o imposto?" ganhou a tabela.
- **Estados › Mapa e ranking**: quatro métricas novas, "Gasto com saúde / educação /
  segurança / previdência", em % da despesa do estado sem os encargos especiais (DCA,
  conta nossa; `estados._gasto_por_area`).
- **Riscos › Custo, rolagem e crises**, o teste de estresse (Caio, mesmo dia: *"veja o
  efeito sobre outras métricas tb, coloque o parâmetro pra mudar a métrica no gráfico
  mesmo"* e *"deixe tbm escolher qual teste mostrar, se todos ou só alguns"*): o gráfico
  ganhou a lista "Métrica" (dívida, PIB, inflação, primário, dólar, Ibovespa e Selic) e
  fichas para ligar e desligar cada episódio, com "Todos". As contas anuais usam os mesmos
  desvios que já moviam a dívida; o mercado repete os 24 meses desde o começo da janela,
  no nível de hoje. O mecanismo é geral (`variantes` e `escolher_series` no `Grafico`,
  `web/src/variantes.ts`): outro gráfico pode usar.
- **"Ver em" nos gráficos de fluxo** (Caio, mesmo dia: *"No gráfico da arrecadação
  Federal, coloque um parâmetro pra mudar o gráfico em % do PIB, veja outras métricas
  parecidas [...] e aplique"*): a lista troca entre reais de hoje (pelo IPCA), % do PIB e,
  na arrecadação, o crescimento real. Em seis gráficos: arrecadação federal, os maiores
  tributos, receita e despesa, para onde vai a despesa, obrigatória × discricionária e o
  INSS (`com_variantes` e `em_reais_de_hoje` em `secoes/base.py`). Ficaram de fora, por
  pedirem série nova do SGS conferida no catálogo: o primário, a dívida e a conta corrente
  em reais (ou dólares). Entraram depois, conferidas: a dívida bruta e a líquida em reais
  (SGS 13761, que o CKAN não lista, e 4478; a razão com o PIB fecha com a 13762 e a 4513),
  o primário em reais de hoje (soma nossa da série mensal) e a conta corrente em dólares.
- **Parecidos atrás de uma lista, em todo o site** (Caio, mesmo dia: *"Aplique isso
  sistematicamente"*; a regra está no CLAUDE.md): gráfico ou tabela parecida fica atrás do
  principal, numa lista ("Gráfico" ou "Tabela"), e conta como um no orçamento
  (`AGRUPAR` em `organizacao.py`, `web/src/alternativas.ts`). Voltaram assim 44 dos 49
  gráficos e tabelas que estavam calculados e fora da tela (o PIB pela oferta e pela demanda, a fome,
  o saneamento, a moradia, o Gini, o desalento, as curvas de juro real, o imobiliário, a
  dívida por vencimento, a carga contra o crescimento, a população, a esperança de vida, a
  previdência dos servidores, os riscos de mercado...), e partes com dois ou três gráficos
  do mesmo tema ficaram com um na tela. A busca acha a peça de trás e a tela abre a lista
  nela. Ficaram fora: os três de Trabalho que repetem Longo prazo (analfabetismo e renda
  por escolaridade), os reservatórios e a tabela de governança de Riscos (sem par
  parecido) e 35 cartões (Trabalho, Juros, Longo prazo, Riscos): cartão não entra em lista
  (Caio, 19/11/2026: *"nos cartões não vamos aplicar por enquanto"*). O Laboratório não mudou: muda com o
  Caio olhando.
- Falta: os municípios um por um (são 5.570; hoje só as capitais têm conta no SICONFI aqui)
  e a receita de cada esfera *depois* dos repasses (o FMI separa o repasse geral, mas não
  quanto vai a estados e quanto a municípios).

**19/11/2026** (Caio: *"continue o laboratório com as propostas [...] essas métricas vão
nos ajudar a ver o desenrolar e de onde está vindo se tiver uma crise, bem como oq
poderíamos ter feito pra prevenir, o foco principal hj está no ajuste fiscal"*; e, sobre as
sugestões: *"Faz tudo, eu aprovo"*). No `main`. Oito peças novas no Laboratório
(`secoes/laboratorio_ajuste.py`, contas em `modelos/ajuste.py`), todas sobre o que já
aconteceu, e uma pergunta:
- **O mercado: de onde vem a pressão** (`#laboratorio/pressao`): o dólar em 12 meses
  repartido entre o que veio de fora e o que é só do Brasil (Federal Reserve, H.10), com as
  cinco maiores altas; e o estudo de evento do Copom, que veio para cá. O **estudo de
  evento dos anúncios fiscais** foi feito (24 datas conferidas em página oficial) e saiu da
  tela no mesmo dia: resultado fraco (Caio: *"Se o resultado for fraco, acho que não
  precisa colocar não"*); a lista e a conta ficam no código, sem serem chamadas.
- **O ajuste fiscal: o que foi feito** (`#laboratorio/reacao-fiscal`): a dívida com outro
  primário desde 2014, por onde o primário já mudou (receita ou despesa, RTN desde 1997), o
  **custo de esperar** (o primário que estabiliza conforme o ano de partida, com a dívida
  do Focus e a faixa do juro neutro) e o teste de Bohn.
- **O prometido e o que veio** (`#laboratorio/promessa`): **a meta original de cada LDO**
  contra o primário do Governo Central (25 leis lidas no Senado, `leis.METAS_DAS_LDOS`;
  abaixo da meta em 14 de 24 anos, e sem 2020 a média não se distingue de zero), o primário
  que o Focus esperava de um a quatro anos antes e a **dívida bruta que o Focus esperava,
  safra a safra**.
- **Pergunta nova, "De onde viria uma crise?"** (a décima; o teto do teste foi de nove
  para dez): copia peças do Laboratório, com "estimativa nossa" no texto.
O Laboratório segue com cinco partes: o estudo do Copom perdeu a parte própria, e os
cartões `dolar-beta` e `copom-dias` saíram da tela (continuam calculados).

## O que vem agora (fase 2)

Na ordem do plano; o que está aqui ainda não foi feito:

1. **Laboratório, o que ficou da leva 1**: o juro neutro e o hiato do Banco Central (lidos
   no Relatório de Política Monetária, com prazo em `leituras.py`) ao lado dos nossos; o
   estudo de evento com uma medida melhor de surpresa (sem a B3, só a curva do Tesouro do
   dia anterior); a decomposição do PIB por habitante com a população em idade de trabalhar
   (ONU), separando demografia de participação.
2. **Laboratório, leva 2** (do plano): controle sintético de episódios, quem ficou com o
   crescimento por faixa de renda, o tom das atas. Do viés das previsões, entraram o do
   Focus e a meta de cada LDO (19/11); faltam os parâmetros de cada orçamento (PIB, inflação
   e receita previstos) contra o que veio. O que sobrou de pressão e ajuste está no
   [PROPOSTAS](PROPOSTAS.md), "Crise e ajuste fiscal".
3. **O gasto, o que falta**: a série do gasto por função no tempo (o COFOG do Brasil desde
   2010) e a despesa por função só da União (o Tesouro publica o COFOG do Governo Central).
   América Latina tem só cinco países com COFOG do governo geral no FMI; Chile, México e
   Colômbia publicam só o governo central.
   **Servidores, o que falta**: o prêmio salarial com a mesma escolaridade (pede os
   microdados da PNAD: a tabela do SIDRA não cruza posição com instrução); a remuneração
   por poder nos estados (o RGF de cada tribunal e assembleia, 27 × 5 chamadas, e sem
   contagem de servidores); a folha por função (professores, policiais, saúde). **Estatais,
   o que falta**: a ficha de cada estadual ([PROPOSTAS](PROPOSTAS.md)) e a série da subvenção
   federal antes de 2021.
4. **A árvore do diagnóstico de crescimento** e o crédito direcionado nas perguntas.
5. **Contador de acesso nosso**: espera o projeto Supabase do sacibras.
6. **Estados e Brasil no mundo** com 6 métricas na lista; Estados › Duas métricas com poucos
   estados (como já é em Brasil no mundo).
7. **O glossário ainda aponta endereços antigos** (`#pobreza/fome`, `#credito/imoveis`).

## Releituras com prazo

A lista inteira sai de `sacibras leituras --todas` (`leituras.py`); a issue `releitura` avisa.
As próximas:

- **até 23/12**: o projeto da LDO 2027 (`relatorios.PLDO_2027`), antes se a issue `tramitação` abrir.
- **até 15/01/2027**: a LDO 2027 no Senado → o ano novo em `leis.METAS_DAS_LDOS`.
- **até 19/02/2027**: as dez perguntas (`perguntas.LIDAS_EM`).
- **até 03/12**: nota fiscal do BC → `relatorios.ELASTICIDADES`.
- **até 14/12**: nota de crédito (`relatorios.NOTAS`; o sisweb estava fora do ar).
- **até 15/12**: quem está no RRF e no Propag (`relatorios.ACORDOS`): o RMGH de 2026 do
  Tesouro não abriu ("Falha na integração THOT/3PRO"); a lista saiu do RMGH de out/2025 e do
  RAF nº 114 da IFI (jul/2026).
- **até 23/12**: resolução do Senado que fixa a CBS de 2027 → `CBS_REFERENCIA_2027` e o texto
  "o Senado ainda fixa" em `impostos.py`.
- **até 31/12**: RPM de dezembro → modelos e faixa do efeito da Selic.
- **até 10/01/2027**: decreto do salário mínimo de 2027 → `leis.SALARIO_MINIMO_NORMAS`
  (o valor vem do SGS 1619; a tela só cita a norma do ano que estiver no dicionário).
- **até 20/01/2027**: teto do INSS de 2027 (portaria de janeiro) → `relatorios.TETO_INSS`.
- **até 22/01/2027**: relatório do 6º bimestre (gov.br/planejamento, relatórios de avaliação fiscal) → `leis.AVALIACOES_2026` e `relatorios.RECEITA_PREVISTA`; em janeiro, trocar também o ano e a LOA da receita. O do 5º foi lido em 25/11/2026 (resultado −89,3 bi, dedução 77,0 bi, após a dedução −12,3 bi; a meta de piso é 0).
- **até 28/02/2027**: aposentadoria média do INSS (BEPS, quadro 15) →
  `relatorios.INSS_APOSENTADORIA_MEDIA`.
- **até 15/05/2027**: avaliações atuariais do PLDO 2028 → `relatorios.SERVIDORES_POR_PODER`
  e `MILITARES_ATIVOS` (as tabelas por poder são imagem no PDF).
- **até 15/07/2027**: Relatório Agregado das Estatais 2027 (Sest) →
  `relatorios.ESTATAIS_POR_ANO`; a resposta da pergunta diz "o menor em cinco anos".
- **até 30/11/2027**: a conferência do PIB trimestral por estado contra RS, PR, MG, BA e ES
  (`relatorios.CONFERENCIA_PIB_ESTADOS`; `scripts/conferir_pib_estados.py` refaz).

## Só do PC

- **Emendas**: ver numa rodada do Actions se o Portal da Transparência (CloudFront com WAF), a
  Câmara e o Senado respondem de fora do Brasil; conferir o pago de 2024 contra o SIGA Brasil.
- Planalto: LDO 2027 (meta de primário, até 15/01), o acórdão do TCU da CBS de 2027 e a LRF
  compilada (limites de pessoal; da nuvem, a Câmara deu 404 e a lei foi lida no Senado). A EC
  132 e a LC 214 saíram desta lista: lidas no texto atualizado da Câmara em 15/11/2026.
- Nota de crédito no `sisweb.tesouro.gov.br` (fora do ar em 14/11), para confirmar o
  histórico depois de mai/2025.
- Fontes que recusam a nuvem, para testar e, se abrirem, pôr no painel:
  - **Quem mais recebe: Lei do Bem e Rouanet** (Caio, 26/11/2026). Baixado do PC e lido no
    mesmo dia ([PROPOSTAS](PROPOSTAS.md), "Gasto tributário por empresa"). Rouanet, dedução do
    IR de empresas na ECF: R$ 2,98 bi em 2025 (R$ 18,3 bi de 2015 a 2025, correntes). Lei do
    Bem, Dirbi 2025, códigos 37 e 38 (exclusão adicional): R$ 11,4 bi, 3.074 empresas. Quem
    capta pela Rouanet ficou fora (Caio: *"deixe assim mesmo no ranking"*). **Falta** o Caio
    decidir se vai à tela, conferir os códigos da Dirbi no anexo oficial e **corrigir a nota
    de Impostos › Isenções e subsídios, que diz que a Receita não publica por empresa**
    (`secoes/impostos.py`).
  - Caged por UF (Ministério do Trabalho) e a tabela do SIDRA dos contribuintes da previdência
    (Demografia: contribuintes por beneficiário).
  - SIOPS e SIOPE: mínimos de saúde e educação dos estados (o TabNet do SIOPS derruba a
    conexão; o SIOPE só tem formulário, e o de indicadores é municipal).
  - Serviços subjacentes do IPCA: achar o código no SGS (a busca de séries dá 502 da nuvem;
    não está no CKAN nem nos códigos vizinhos).
  - Índices de preço e quantidade das exportações do MDIC (`balanca.economia.gov.br/balanca/IPQ/`,
    certificado vencido).
  - Déficit habitacional da Fundação João Pinheiro (403 da nuvem; ver se sai com regularidade).
  - ICMS modal por estado (o Confaz não respondeu; sem tabela oficial, são 27 leis).
  - O calendário do IBGE na caixa "O que sai esta semana" da entrada: a nuvem é recusada e as
    fotos usaram um calendário fabricado; conferir do PC que a caixa abre com o de verdade.
- **Números que a tela dá como oficiais e se conferem na fonte** (25/11/2026; a peça leva o
  aviso até a conferência; ao conferir, tirar o aviso e anotar a data no comentário):
  - **Aporte das estatais** (`fontes/sest.py`, que lê sozinho a planilha do anexo I da
    edição mais nova): a tela usa a soma das empresas na planilha, que dá o retorno de 2025 da p. 17 (R$ 13,1 bi); a tabela-resumo da
    p. 86 traz aporte maior em todos os anos (2025: 3.418,3 contra 1.709,1), e a nota diz isso.
    Perguntar à Sest (ou ver o relatório de 2025, ano-base 2024, que não está na página) qual
    vale. O de 2024 não publica retorno.
  - **Vagas do Caged** (`trabalho.py`): o link da fonte vai à página do Novo Caged no MTE
    (abre no mês mais novo, com o "Sumário executivo.pdf" e o "Tabelas.xlsx", que fica numa
    pasta do Google Drive). Comparar o saldo do mês e de 12 meses do sumário com o painel; se
    a diferença for pequena, o aviso pode sair. Se o MTE puser as tabelas em endereço fixo,
    trocar pelo saldo dele.
  - **Reservatórios** (`riscos.py`): o painel de energia armazenada do ONS
    (`ons.org.br/Paginas/resultados-da-operacao/historico-da-operacao/energia_armazenada.aspx`),
    "SIN", contra o cartão do painel no mesmo dia.
  - **Razão 10/40 (Palma)** (`pobreza.py`): o IBGE publica o índice na Síntese de Indicadores
    Sociais (`ibge.gov.br/estatisticas/sociais/trabalho/9221-sintese-de-indicadores-sociais.html`,
    403 da nuvem). Se a planilha trouxer o número, pôr a regra em `links.py`, marcar oficial e
    conferir contra a conta do painel.

## Espera o Caio

- **Olhar as emendas** (29/11): a pergunta nova, a das estatais juntada (saíram dela os blocos
  "Por dentro" e o do primário, que seguem nos Dados) e a tabela por partido.
- **Servidores e estatais foram ao `main`** (Caio, 19/11/2026: *"Pode manter assim"* e
  *"Vai pro main e deploy"*), com as perguntas agrupadas por tema. Segue para olhar quando
  der: a comparação de rendimento é de médias, sem controlar a escolaridade (o texto diz);
  na aposentadoria, o servidor é de jul/2025 e o INSS de set/2026; saíram da tela o primário
  mês a mês e o cartão da obrigatória em % do PIB. O tema "Governo: dívida, gasto e
  impostos" já tem cinco perguntas das seis que cabem: a próxima dele pede dividir o tema
  (por exemplo, "Dívida e impostos" e "Gasto, servidores e estatais").
- **Olhar as peças de 19/11**, que foram ao `main` (Caio: *"junte ao main"*). O que
  decidi sozinho e pode ser trocado: (1) "só do Brasil" no dólar é um resto e a faixa é
  estreita quando o dólar lá fora quase não se mexe; (2) o segundo cenário da dívida é piso
  de 1 % do PIB (a média de 2003 a 2013 dava 33 % do PIB, longe demais do que a conta
  mede); (3) pela regra do resultado fraco, do teste de Bohn ficou só a tabela dos
  dois períodos (o cartão e o gráfico saíram da tela); a meta da LDO fica inteira (Caio:
  *"Pode tirar só o do Bohn"*); (4) a meta da LDO é a cheia, sem o abatimento de PPI e PAC que a lei
  deixava de 2007 a 2014; (5) a décima pergunta passou do teto de nove: se pesar, a
  candidata a juntar com ela é "O que o mercado espera do Brasil?".
- **Na página traduzida para o inglês**, a 390 px, a tela "O prometido e o que veio" passa
  17 px do quadro (a unidade "pp do PIB" vira "percentage points of GDP" no cartão); em
  português cabe. Já era assim com o cartão do teste de Bohn.
- **Olhar o Laboratório e a pergunta do gasto**: os textos dizem o que a conta acha e onde
  ela é fraca. Pontos a conferir: a regra de Taylor dá 11,7 % contra a Selic de 13,75 %; o
  juro neutro vai de 5,1 % a 7,2 % conforme o método; o estudo de evento acha 4,5 pb no juro
  de 2 anos por 0,25 pp de surpresa (fora 2020).
- **Olhar as nove perguntas de novo**, agora com posição: cada resposta e cada "Juntando
  as peças" afirma o que o dado mostra e marca o que é disputado. Diga onde afirmei demais
  ou de menos. Prazo de releitura: 16/02/2027 (`perguntas.LIDAS_EM`).
- **Contador de acesso nosso** (Caio, 16/11/2026: *"a gente mesmo não pode saber quem
  acessou?"*): o site é estático, então a contagem precisa de um lugar para gravar. A
  proposta: um projeto Supabase só do sacibras (separado do finance_agent), com uma tabela
  que soma visitas por dia, página e termo de busca, sem cookie, sem IP e sem identificar
  ninguém. Falta o Caio criar o projeto (ou dizer para usar outro serviço).
- **Os 22 alertas que saíram do painel**: a lista está em `alertas.NO_PAINEL`; se algum
  fizer falta, volta trocando por outro.
- **FGV**: IGP-M e capacidade instalada saíram da tela (os termos vedam divulgar). Voltam
  com autorização por escrito da FGV ([PROPOSTAS](PROPOSTAS.md)).
- **Domínio**: a imagem de compartilhamento (`og:image`) usa `ENDERECO` em `web/vite.config.ts` (também o crédito escrito nas imagens dos gráficos)
  (hoje `https://jabiraka.github.io/sacibras/`); com domínio novo, trocar ali e em
  `anterior.SITE`.
- **Previsões próprias** de IPCA, desocupação e o PIB agora com indústria, varejo e serviços:
  fora por enquanto (Caio, 15/11/2026: *"sem próprias previsões por enquanto"*).
- Para olhar: Atividade › PIB tem seis gráficos em três pares (o PIB e a demanda privada;
  quem produziu e quem comprou; oferta e demanda em linhas). Se pesar, o par de linhas é o
  candidato a sair: a tabela com a escolha do período já dá a taxa de cada parte.
- Selo "dado anterior" na peça que ficou com o dado da véspera (o campo `mantidos` já está no
  `painel.json`).
- Tarefa agendada que relê os relatórios e abre PR ([PROPOSTAS](PROPOSTAS.md)).
- **Estados**: em que métrica Estados abre e o mapa a 1280 px; no [PROPOSTAS](PROPOSTAS.md),
  "Achados da revisão das telas", para uma sessão própria (Caio, 15/11/2026).
- Para olhar: a PTF estendida (2024 e 2025) é estimativa do que já passou, com dado oficial,
  não previsão. O ponto usa o capital humano da PNAD, que sobe mais devagar que o da PWT; a
  barra vai até a versão com o ritmo da PWT. Quando sair a PWT 12, comparar e, se a
  diferença for grande, rever a escolha.
- Para olhar: em Brasil no mundo, a PTF da Turquia (109 % da dos EUA) e a da Argentina
  passam a de vários países ricos; é o número da Penn World Table (PPC de cada ano), não erro
  daqui. O elo `#mundo/m-…` leva uns 4 s para trocar a métrica (já era assim).
- Para olhar: a ficha do estado tem agora 9 abas (quatro números à vista, o resto em "Mais
  números"); a CAPAG e o acordo da dívida aparecem com posição no ranking, como se fossem
  número.

## Dados estranhos na fonte (anotados na tela)

- Centis do IRPF de 2018 (Receita): o 0,01 % de cima com R$ 948 bi de renda (115 e 162 nos
  vizinhos) e a renda total do ano inflada junto: o ano fica em branco no gráfico do topo.
- RREO da União: o déficit do FCDF cai de R$ 8,5 bi (2024) para R$ 4,0 bi (2025) sem
  explicação; fica fora da previdência dos servidores.
- Previdência dos estados: saltos de registro (DF em 2023, SC em 2024, MS zerado em 2023-24;
  PI sem o Anexo 04 em 2021 e 2023).
- Caged por setor (SGS): os 11 subsetores de serviços não somam o total (falta ~1,15 mi em
  set/2026); a diferença vai numa linha "Demais serviços".
- Tesouro Direto: `tesouro_direto.curvas` fazia média com taxa 0,00 (lado sem negócio) e
  guardava linha sem preço; corrigido em 15/11 (a inflação implícita antiga de Juros pode
  mudar um pouco no próximo build).
