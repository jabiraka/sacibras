# Propostas

O que foi pedido ou pensado e ainda falta, por assunto. Pedido novo vira linha aqui antes de
virar código; o que fica pronto sai (a história está no git e no
[PROXIMOS-PASSOS](PROXIMOS-PASSOS.md) da época). A ordem do que fazer agora fica no
[PROXIMOS-PASSOS](PROXIMOS-PASSOS.md).

Última atualização: 09/12/2026 (o imposto por faixa de renda, desenho em [PROPOSTA-IMPOSTO-POR-RENDA](PROPOSTA-IMPOSTO-POR-RENDA.md); antes, 03/12/2026: o ICEI da CNI e o que ficou do PMI; antes, 29/11, as emendas parlamentares; antes, 20/11, os indicadores clássicos que ficaram em espera).
Na primeira sessão da nuvem de 15/11 entrou quase tudo o que estava aqui (PIB pela oferta e demanda privada, ciclos da Selic alinhados, riscos de mercado, dívida
e jurídicos, estados com CAPAG, limites, previdência, exportações, RRF/Propag e capitais,
séries novas em mercados, mundo, setor externo, trabalho, pobreza, demografia e impostos,
busca, tradução e acabamento). Abaixo, só o que ficou: o que depende do PC está marcado e
repetido no PROXIMOS-PASSOS.

## Imposto por faixa de renda (Caio, 09/12/2026)

A v1 está no site ([PROPOSTA-IMPOSTO-POR-RENDA](PROPOSTA-IMPOSTO-POR-RENDA.md), seção 9).

**Imposto menos o que se recebe e as faixas de salário mínimo**: feitos em 09/12/2026 (seção 10
da proposta). Ficou de fora:

- O gasto em espécie (SUS, escola pública) por décimo: é a maior parte do que o governo "dá"
  nos estudos CEQ, mas a POF não mede, e repartir é hipótese disputada. Se entrar, no
  Laboratório e em faixa.
- A ordem pela renda antes das transferências (a "renda de mercado" do CEQ): muda quem está no
  1º décimo (aposentados sem outra renda descem). Seria uma terceira vista.
- A conferência do Bolsa Família e do BPC da POF contra o pago (MDS, Tesouro): a POF capta
  R$ 194 bi por ano de assistência; falta ler o pago com fonte e data.

Falta, além disso:

- **A reforma do consumo por décimo** (IBS e CBS com *cashback*): é cenário montado, só com o
  "sim" do Caio.
- O topo: emendar os centis do IRPF à POF (a POF quase não vê o 1 % mais rico). Escolha
  disputada; se entrar, vai como variante, não como central.
- O corte de ICMS da LC 194/2022 por produto: hoje dilui no grupo do nível 12 da TRU. Resolve
  sozinho quando a TRU nível 68 de 2023 sair (rodar `sacibras pof` de novo).
- IRPJ e CSLL na faixa, rateados pela renda de capital da POF.
- Conferir contra o estudo do Ipea na POF 2017-18, com a citação lida (não de memória).

## Emendas parlamentares (Caio, 29/11/2026)

A v1 está no site ([PROPOSTA-EMENDAS](PROPOSTA-EMENDAS.md)). Falta:

- Municípios que mais e menos recebem por habitante (pede a população por município).
- Pix pelo Transferegov: quanto tem plano de trabalho aprovado, e o que a LC 210/2024 exige
  (a ler).
- Partido na época do pagamento (hoje é o mais recente).
- Conferir o pago de 2024 contra o SIGA Brasil.
- Gráfico em pontos por função, no lugar das barras empilhadas.

## PMI e antecedentes da indústria (sessão de 03/12/2026)

Pergunta do Caio: *"Temos o PMI?"* Entrou o ICEI da CNI (Atividade › Indicadores do mês, atrás
de "Indústria, varejo e serviços"; `fontes/cni.py`, licença em `licencas.CNI`). Ficou de fora:

- **PMI da S&P Global**: dado pago e com marca registrada; os termos (pmi.spglobal.com e a
  política de citação da S&P Global Market Intelligence) deram 403 da nuvem, então a licença
  não foi lida. Só entra com a licença lida (abrir no navegador) ou autorização da S&P.
- **Focus de produção industrial**: o BC parou de coletar em 13/09/2021 (testado em
  03/12/2026); por isso a indústria também não entra no "Saiu por último".
- **Utilização da capacidade (FGV, SGS 28561)**: vedada (`licencas.FGV_IBRE`).
- **Carga de energia (ONS, CC BY)**: testada como antecedente e descartada: correlação do
  crescimento em 12 meses com a PIM-PF de 0,17 (2012–2026, sem 2020–21) a 0,37 (2022–2026), e
  em set/2026 a carga subiu 4,3 % com a indústria em −2,5 %. O arquivo mensal só vai até
  09/2026 (out e nov zerados).
- **EPE (consumo industrial) e ANP (vendas de diesel)**: a EPE só tem resenha em PDF; o
  endereço da ANP que tentei deu 404. Não testados a fundo.
- **Sondagem Industrial da CNI** (utilização da capacidade da própria CNI, emprego, estoques):
  mesma página e mesma licença do ICEI; entra se o Caio quiser.
- **ICEI sem download**: a CNI não diz que pode reproduzir. Trocar `exporta` se ela
  responder.

## Fora, por decisão do Caio

- **B3**: tirada do projeto em 25/11/2026 (o código foi apagado). O que depende dela (IFIX, DI,
  probabilidade do Copom, cupom de IPCA curto, Ibovespa com dividendos, inflação implícita
  antes de mai/2029) fica fora.
- **Desemprego de equilíbrio (NAIRU)** (14/11/2026): o BC não publica número oficial; só há
  um estudo no blog do BC e o hiato do produto do RPM. Não entra.
- **Fonte não oficial** nos Riscos (EMBI, CDS) e cenário montado pela pessoa fora dos três
  simuladores.
- **Previsões próprias** (15/11/2026, *"sem próprias previsões por enquanto"*): IPCA e
  desocupação por modelo sazonal e o PIB agora com indústria, varejo e serviços.
- **FGV IBRE** (15/11/2026; Caio: *"podemos só mostrar se for permitido"*): os termos de
  uso vedam reproduzir e divulgar sem autorização
  ([FONTES](FONTES.md#licença-do-dado-o-privado-só-vai-à-tela-se-a-licença-deixar-e-nunca-com-download)).
  Saíram da tela o IGP-M (Inflação › Outros índices) e a utilização da capacidade instalada
  (Atividade); ficam fora a decomposição do IGP-M (IPA, IPC e INCC; o detalhe por grupo e
  item é por assinatura) e o Observatório da Produtividade (PTF trimestral, por setor e
  regional). A PTF anual entrou pela Penn World Table, de licença aberta. Com autorização
  por escrito: `mostra=True` em `licencas.FGV_IBRE` e os gráficos de volta.

## Falta, por assunto

**Juros e Selic**
- Faixa de erro do modelo de 2024, se o BC publicar; efeito por grupo de preços (idem).

**Inflação e Trabalho**
- Serviços subjacentes: achar o código no SGS (**do PC**).
- Caged por UF (**do PC**).

**Riscos**
- Alerta contra outros países: previdência (achar par em fonte oficial com o mesmo número
  para todos; reservas, volatilidade do câmbio e hiato de crédito já entraram).

**Contas públicas e Impostos**
- O imposto de hoje ao lado na reforma: ICMS modal por estado (27 leis; **do PC**, o Confaz
  não respondeu da nuvem). O que muda por estado com a cobrança no destino: não há número
  oficial por estado (só a regra de partilha, que já está no gráfico).
- Alíquotas do Imposto Seletivo: a LC 214 deixa para lei ordinária; entra quando sair.
- Gasto tributário antes de 2014: a Receita só publica em PDF; fica fora sem conferência.
- Gasto tributário por empresa e por setor de atividade (Caio, 26/11/2026). **Do PC, em 26/11,
  o que se dizia abaixo caiu em parte**: a Receita **publica por CNPJ**, em
  `arquivos.receitafederal.gov.br/index.php/s/gn672Ad4CF8N6TK?dir=/Dados/Obrigacoes_Acessorias`:
  `DIRBI/renuncia-por-regime-{2024,2025,2026,acumulado}.zip` (107 a 175 MB, com dicionário) e
  `ECF/renuncia-irpj-csll-ecf.csv` (46 MB). **Lidos em 26/11** (baixam pelo `curl` em
  `arquivos.receitafederal.gov.br/public.php/dav/files/gn672Ad4CF8N6TK/Dados/…`). ECF: `|`,
  uma coluna por benefício de IRPJ e CSLL, 2015 a 2025, com `pronac_deducao_ir` (Rouanet;
  sem Lei do Bem). Dirbi: CSV por mês, com CNPJ, nome, CNAE, `Código_IN`, tributo e valor; a
  Lei do Bem são os códigos 30 a 43 (lidos em reprodução não oficial do anexo, IN RFB
  2.241/2024; a oficial não abriu), e a Rouanet não apareceu nos itens lidos. Em 2025, os
  códigos 30 a 43 somam R$ 17,8 bi; o 30 (despesa operacional) varia entre empresas, por isso
  o ranking usa 37 e 38. O `ano-base-2021.xlsx` do MCTI tem "Valor Aprovado" por empresa
  (R$ 21,8 bi, 2.675 empresas; pelo tamanho parece gasto e não imposto, não conferido). A
  Portaria RFB 745/2026, vista só em notícia, fala em CNPJ, razão social, CNAE e valores, e
  precisa ser lida na fonte. O MCTI tem o valor aprovado por empresa da Lei do Bem só dos
  anos-base 2018 a 2021 (`…/lei-do-bem/paginas/mecanismos-de-transparencia`; abre no navegador,
  403 no `curl`). A Rouanet responde em `api.salic.cultura.gov.br/api/v1/incentivadores?sort=total_doado:desc`
  (114 mil incentivadores, total desde o início, em reais correntes; `projetos/<pronac>` traz as
  captações com data; o endereço `…/doacoes` de cada incentivador dá 404). O Salic Comparar dá
  403 no `curl`. O que segue é o que se viu antes, da nuvem:
  **Lei do Bem** (MCTI): planilhas consolidadas dos relatórios anuais (RDA) com valor do benefício e
  da renúncia por empresa, em `gov.br/mcti/pt-br/acompanhe-o-mcti/lei-do-bem` (e `…/lei-de-tics`,
  dicionário de dados); a página põe captcha a quem não é navegador, então **só do PC**. Agregado
  noticiado: 4.598 empresas e R$ 15,8 bi de renúncia no ano-base 2025 (a conferir na fonte).
  **Rouanet** (Cultura): o catálogo aberto (`dados.turismo.gov.br`, Salic) parou em 25/01/2022 e a
  API `v1` saiu do ar; o dado vivo está no Salic Comparar (`aplicacoes.cultura.gov.br/comparar/
  salicnet`, 403 da nuvem) e no VerSalic. O CSV de 2022 traz o total incentivado por empresa
  (R$ 20,3 bi desde o início; Petrobras 1,66, BNDES 0,57, BB 0,57, Vale 0,56) e não entra: é de
  uma vez só, sem atualização. Entra se o Salic Comparar tiver exportação regular. Zona Franca
  (Suframa) não olhado. Subsídios diretos: entraram em 26/11 (OSU, por programa e por área). O Proagro e o crédito rural
  entraram também (SGS e RTN). Crédito rural por programa e fonte de recurso (Pronaf, Pronamp,
  poupança rural, LCA…): o SICOR do BC (`olinda.bcb.gov.br/…/SICOR/versao/v2/odata`, conjunto
  `FonteRecursos` ou `ProgramaSubprograma`) abre da nuvem, mas cada consulta leva mais de 100 s
  ou dá 504/500; testar do PC, por mês, ou pelo CSV da Matriz de Dados do Crédito Rural (MDCR).
- Multiplicador de receita da SPE: só se sair com regularidade (estudo avulso não entra).

**Decomposições** (feitas em 15/11/2026: IPCA por grupo, PIB pela demanda e pela
oferta, fatores da dívida e da desocupação, carrego do PIB). O que ficou de fora:
- IPCA pelas categorias do BC (serviços, industriais, alimentação no domicílio, administrados):
  o SGS dá a variação, não o peso; sairia dos subitens do IBGE, classificados um a um.
- IPCA por grupo antes de dez/2020 (tabelas 1419 e 2938 do SIDRA, com outra estrutura de pesos).
- Massa de renda = gente ocupada × rendimento médio; crédito por pessoa física e empresa.
- Exportações em preço × quantidade (índices do MDIC; **do PC**).
- A tabela oficial de fatores condicionantes da DBGG (só na nota mensal do BC, em planilha
  com poucos meses): ler à mão ou achar o arquivo com a série.
- Prévia de dado atrasado que ainda não tem conta: pobreza e Gini (PNAD anual), carga
  tributária (OCDE, dois anos) e PIB dos municípios (2023). Nenhuma tem indicador mensal
  bom o bastante; ficam sem prévia até aparecer um.

**Estados**
- Mínimos de saúde e educação (SIOPS e SIOPE; **do PC**).
- PIB trimestral por estado: o que ficou de fora é a série do estado no tempo na ficha ("Um
  estado por dentro"); a conferência automática contra os institutos estaduais (o arquivo muda
  de nome a cada trimestre; hoje é à mão, uma vez por ano); e agropecuária por estado para
  corrigir o trimestre da safra (LSPA), onde a conta mais erra (RS).
- Escolher o período nas métricas que ainda não têm a lista (Caio, 15/11/2026: *"escolher a
  data em outras métricas além do crescimento do PIB"*; entraram trabalho, Gini, pobreza,
  PIB por habitante e peso, concentração, inflação, IBC-R em 12 meses e crédito). Faltam as
  contas do governo do estado (pessoal, dívida, RCL, primário, ICMS: uma consulta ao SICONFI
  por período e estado), exportações e arrecadação federal (mais downloads por mês) e a prévia
  do PIB pelo IBC-R (a faixa de erro é de um ano só). A lista vale no mapa e no ranking; a
  tabela completa e "Duas métricas" seguem no período mais novo.

**Setor externo**
- Preço × quantidade das exportações (índices do MDIC; **do PC**, certificado vencido).

**Pobreza**
- Déficit habitacional da Fundação João Pinheiro (**do PC**; ver se sai com regularidade).

**Demografia**
- Contribuintes por beneficiário (tabela do SIDRA; **do PC**).

**Tela, busca e tradução**
- Domínio (com ele, trocar `ENDERECO` em `web/vite.config.ts` e `anterior.SITE`).
- Agenda: as reuniões do Copom na caixa "O que sai esta semana" (não há API de datas
  futuras; só lendo o calendário publicado pelo BC).

## O que incluir e tirar (conversa de 16/11/2026)

Caio: *"Os simuladores tem mto erro né, melhor focarmos no que podemos pegar e fazer."* O
"Saiu por último" (o número contra o Focus, na entrada) entrou no mesmo dia. Fica:

- **Fora**: o efeito de política futura sobre PIB e emprego, e o simulador de imposto com
  a base parada (*"a base parada não sei se fica factível, as pessoas se ajustam"*). Com as
  regras afrouxadas no mesmo dia, o de imposto volta no Laboratório, com o comportamento
  na conta e o resultado como faixa ([PLANO-FASE-2](PLANO-FASE-2.md), leva 4).
- **"Minha inflação" é do finjabs**, não daqui (*"eu queria que o finjabs fizesse essa
  conta"*): está no PROPOSTAS de lá, M174. Quando existir, Inflação › Por tipo de preço
  aponta para ela; corrigir um valor pela inflação já existe lá
  (`finjabs.com.br/calculadora/corrigir-valor-pela-inflacao`) e pode ganhar o mesmo elo.
- **Páginas de pergunta**: feitas em 16/11/2026 (oito, em `perguntas.py`). Falta a série do
  crédito direcionado (SGS) na do juro alto e a árvore do diagnóstico de crescimento.
- **Onde estou na renda** (PNAD e centis do IRPF) e **quanto do meu salário é imposto**
  (IRPF e INSS pela lei lida): a segunda é conta do finjabs; a primeira pode ser daqui
  (Pobreza › distribuição), com um campo só. Pede o "sim" do Caio, por ser entrada da pessoa.
- **Contar acesso por pergunta, parte e termo de busca**, nós mesmos (Caio, 16/11/2026):
  um projeto Supabase só do sacibras, uma tabela de contagem por dia (página, termo,
  idioma, de onde veio), gravada por uma função que só soma; sem cookie, sem IP, sem
  identificar pessoa. Dizer no rodapé o que se conta. Espera o projeto.
- **Riscos**: o painel de alerta foi de 39 para 17 em 16/11/2026 (`alertas.NO_PAINEL`).
  Falta: as partes de 6 para 3, os reservatórios irem para Atividade e a tabela de
  governança sair.
- **Crescimento e longo prazo, o que dá para pegar** (Caio: *"há muitas teorias de
  crescimento e longo prazo, não sei oq dá pra encaixar"*). Só dado publicado ou conta
  nossa sobre ele, sem previsão:
  - **De onde veio o PIB por habitante**: crescimento = produtividade por ocupado × parcela
    da população que trabalha × parcela em idade de trabalhar (IBGE; conta nossa, fecha com
    o número oficial). Mostra o fim do bônus demográfico: quanto do crescimento desde 1990
    veio de ter mais gente trabalhando, que acabou, e quanto de produtividade.
  - **Convergência**: o PIB por habitante do Brasil em % do dos EUA desde 1950, com Coreia,
    Chile, México, China e Turquia (Penn World Table, já lida). É o gráfico da "armadilha
    da renda média".
  - **Hiato do produto e juro neutro**: o BC publica os dois no Relatório de Política
    Monetária (trimestral; o neutro, uma vez por ano) e a IFI publica o hiato. Leitura à
    mão com prazo (`relatorios.py`, `leituras.py`). Com eles, o juro real ao lado do
    neutro diz o quanto a Selic aperta, sem modelo nosso.
  - **Duas métricas no tempo** (o gráfico de pontos que já existe, com um ponto por ano):
    desocupação × inflação de serviços (a curva de Phillips), crescimento do PIB × variação
    da desocupação (a lei de Okun), termos de troca × câmbio. A teoria em uma frase e o
    dado dizendo se ela aparece ou não no Brasil; não é previsão.
  - **Termos de troca** (Funcex pelo Ipeadata ou os índices do MDIC, **do PC**) e o peso
    das commodities na exportação (Comex Stat): o quanto o crescimento acompanha o preço do
    que se exporta.
  - **Indústria de transformação em % do PIB** desde 1947 (IBGE, contas nacionais), contra
    países de renda parecida: a desindustrialização em um gráfico.
  - **Educação**, que hoje não tem lugar próprio: Ideb (Inep, a cada dois anos), PISA
    (OCDE, a cada três) e anos de estudo (PNAD), por estado onde houver. É o capital
    humano da conta do crescimento.
  - **Crédito direcionado** em % do crédito total (SGS): serve à página do juro alto.

## Crise e ajuste fiscal (sessão de 19/11/2026)

Caio: *"essas métricas vão nos ajudar a ver o desenrolar e de onde está vindo se tiver uma
crise, bem como oq poderíamos ter feito pra prevenir, o foco principal hj está no ajuste
fiscal, mas temo que o governo não queira implementar"*; e *"Faz tudo, eu aprovo"*. Entrou
tudo o que estava aqui (meta de cada LDO, dívida esperada por safra, custo de esperar e a
pergunta da crise; o estudo dos anúncios fiscais foi feito e saiu). Ficou:

- **Os parâmetros de cada orçamento contra o que veio** (PIB, inflação e receita previstos
  no PLOA): a outra metade do "viés do governo". Leitura à mão de umas vinte mensagens
  presidenciais, com prazo.
- **O mundo ou o Brasil, para o juro longo e a bolsa**: a mesma conta do dólar com o juro
  real de 10 anos contra o dos EUA (já lido em Riscos) e com o Ibovespa contra um índice de
  emergentes (falta fonte oficial e aberta para o índice).
- **Receita de uma vez só nos episódios**: separar, na tabela "receita ou despesa", o que
  foi receita extraordinária (concessões, dividendos, Refis; o RTN tem as linhas) do que
  ficou.
- **Testado e fora da tela: o estudo de evento dos anúncios fiscais** (Caio, 19/11/2026:
  *"Se o resultado for fraco, acho que não precisa colocar não"*). Com 24 datas conferidas
  e janela de dois pregões, o juro de 5 anos subiu em 8 de 12 anúncios de menos aperto e
  em 5 de 9 de mais aperto: não se distingue do acaso. Volta se houver medida melhor: a
  hora de cada anúncio (quase nenhuma página oficial dá) e o juro do dia (a B3 está
  desligada). A lista (`relatorios.ANUNCIOS_FISCAIS`) e a conta ficam no código.
- **Meta da LDO com o abatimento**: refazer a comparação com a meta já descontada do PPI e
  do PAC efetivamente usados (2007 a 2014), que está nos relatórios de cumprimento de meta.
- **Testado e fora**: a correlação móvel entre o juro prefixado de 5 anos e o dólar (dias
  em que os dois sobem juntos como sinal de prêmio de risco). É positiva quase sempre desde
  2013 (entre 0,2 e 0,7), sem marcar 2015 nem 2024 melhor que os outros anos, e custa 45 s
  de build (uma curva por dia). Não entra.

## A LDO 2027 e a conta da dívida (sessão de 25/11/2026)

Entraram o projeto da LDO 2027 e a conta nossa da dívida por cenário (ver o
[PROXIMOS-PASSOS](PROXIMOS-PASSOS.md)). Ficou:

- **O simulador da LDO com controle por ano** (hoje cada controle soma o mesmo tanto de 2027
  a 2035) e com a inflação separada do juro.
- **O erro da meta conforme a antecedência**: a conta usa o mesmo erro (0,6 pp) em todos os
  anos, mas as metas de 2028 a 2030 são indicativas e costumam ser revistas; medir pede ler
  as metas indicativas de cada LDO desde 2024 (antes eram de três anos, nos anexos).
- **O juro pela Selic do Focus**, no lugar do que fecha com a dívida do Focus: pede o quanto
  da dívida acompanha a Selic (a tabela 13 do Anexo V dá a sensibilidade do Tesouro) e uma
  hipótese para depois de 2030.
- **A mesma peça a cada PLDO** (abril) e a cada LDO sancionada: hoje os nomes dizem 2027.

## Equilibre o primário em página própria, o que ficou de fora (16/12/2026)

Entrou a página própria, com explicações e só propostas que melhoram o primário (ver o [PROXIMOS-PASSOS](PROXIMOS-PASSOS.md)). Ficou:

- **O que piora o resultado**: o reajuste do Bolsa Família (−R$ 22,7 bi), o Pé-de-Meia
  (−R$ 9,6 bi), o Desenrola 3.0 (−R$ 5,0 bi), proibir as bets (−R$ 5,3 bi) e canetas no SUS,
  Pix MEI e perdão a MEIs (−R$ 3,9 bi), todos do RAF nº 118 da IFI, saíram a pedido do Caio.
  Poderiam voltar como uma linha "pressões já anunciadas" na partida, se ele quiser.
- **O teto de cinco partes**: o Laboratório passou a ter seis; a parte que é só simulador não
  conta (`partes_que_contam`). Se o Caio preferir manter cinco de verdade, o PIB por habitante
  desde 1950 pode ir para Atividade, que tem três.

## Equilibre o primário ao longo do tempo, o que ficou de fora (14/12/2026)

Entrou o gráfico de 2027 a 2035 e a 2ª etapa do pacote (ver o [PROXIMOS-PASSOS](PROXIMOS-PASSOS.md)). Ficou:

- **IR maior sobre JCP**: a nota 009/2026 do Cetad (Receita) estima R$ 5,98 bi em 2027 com
  mais 2,5 pontos no IRRF; não entrou porque é uma nota de cenário, não proposta em debate.
- **Imposto sobre grandes fortunas**: sem estimativa oficial recente.
- **Limites nos gastos obrigatórios** (tarde de 14/12): INSS, BPC, folha e pisos são cálculo
  próprio, sem estimativa oficial; somam sem interação com o salário mínimo, a revisão do
  INSS e o reajuste dos servidores, que cortam a mesma despesa; os pisos só economizam se o
  gasto acompanhar o piso; e não dizem que mudança de lei ou da Constituição faria o corte.
- **Os controles deslizantes** levam o efeito em linha reta a partir do valor de partida; um
  corte de 100 % das emendas ou do abono não conta o que volta por outro lado.
- **Penduricalhos em todos os níveis**: a decisão do STF de 25/03/2026 (limite de 35 % do
  teto) e os R$ 20 bi pagos acima do teto (República.org) somam estados e municípios; o
  simulador é do Governo Central, por isso só os R$ 2 a 3 bi da União.
- **O espaço do PLP 114** (a IFI fala em uns R$ 10 bi): falta o número por ano.
- **Interação entre as propostas** e o efeito do primário maior sobre os juros: a dívida usa
  os juros e o crescimento do projeto da LDO.
- **A conferir**: o IOF dos títulos isentos (R$ 4 bi, só a imprensa, SBT News de 07/12) e os
  supersalários (R$ 3 bi, fala do ministro); a IFI deve estimar a 2ª etapa no RAF de
  dezembro, e aí trocar os números do governo pelos dela.

## Equilibre o primário de 2027, o que ficou de fora (13/12/2026)

Entrou o simulador com 15 propostas (ver o [PROXIMOS-PASSOS](PROXIMOS-PASSOS.md)). Ficou:

- **Piso da saúde e da educação pela inflação**: falta um número oficial do piso de 2026 e do
  efeito; a IFI só cita a ideia.
- **Imposto maior sobre JCP, LCI/LCA e bets**: sem estimativa regular para 2027 (as de 2025
  eram da MP 1.303, que caducou).
- **Supersalários**: as estimativas variam muito e nenhuma sai com regularidade.
- **Contingenciamento**: é o mecanismo que já existe, não uma proposta; a peça poderia mostrar
  quanto teria de ser bloqueado para cumprir o piso.
- **Interação entre as propostas** (o mínimo menor também baixa o abono e o BPC) e **grupos
  que se excluem** (cortar 20 % dos benefícios contém o corte de 10 % do pacote).
- **Os números que só a imprensa leu**: o custo de R$ 413,2 mi por real do mínimo e a reserva
  de R$ 9,1 bi para os servidores; reler no Anexo V do PLOA e na PLDO (`leituras.py`).

## Estatais por dentro (sessão de 25/11/2026)

A ficha de cada estatal saiu só com o Anexo I da Sest (anual, 2021 a 2025). Para ir além:

- **Trimestral e desde 2010, só das listadas** (Petrobras, Banco do Brasil, Banco da Amazônia,
  Banco do Nordeste, Telebras): os demonstrativos na CVM (`dados.cvm.gov.br`, DFP e ITR,
  dados abertos do governo; abre da nuvem). Traz também dívida, caixa e o fluxo de caixa,
  que a Sest não tem. O preço da ação e o valor de mercado ficam fora (vêm da B3).
- **Os bancos sem ação na bolsa** (Caixa, BNDES): o IF.data do Banco Central, trimestral
  (API Olinda, abre da nuvem).
- **2020 e antes**: as edições antigas do Anexo I têm outro desenho (um bloco por empresa);
  a de 2025 traz 2020, com números de 2023 e 2024 diferentes dos da edição de 2026.
- **O custo por dentro, além da DVA** (Caio, 26/11/2026: *"Ver quais foram os maiores
  custos dela"*): a DVA da Sest separa folha, compras, impostos, juros e depreciação, mas não
  abre a folha (salário, benefícios, previdência), nem o custo por atividade (no Correios, a
  entrega universal contra a encomenda), nem a qualidade do serviço. Para as listadas, a DRE
  na CVM separa custo dos produtos, despesas de vendas e administrativas; para os Correios, só
  as demonstrações em PDF no site deles (uma por ano, lidas à mão). O salto da folha dos
  Correios em 2025 (de 54 % para 81 % dos recursos) merece a nota explicativa deles antes de
  ir à tela com causa.
- **A remuneração média** e a pirâmide de idade dos empregados: a planilha de 2026 traz
  vazio ou outro número em 2024 e 2025; voltar quando a Sest corrigir.

## O Simples (sessão de 26/11/2026)

A pergunta "Quanto custa o Simples, e vale manter?" mede o custo (gasto tributário da
Receita) e deixa em aberto o retorno. Para fechar a conta do "vale a pena":

- **Emprego nas empresas do Simples**: a RAIS tem a marca de optante (`Ind Simples`) por
  vínculo, mas só em microdados (vários GB, no FTP do MTE); daria o emprego e o salário no
  Simples contra fora dele, ano a ano. Não diz o efeito do regime, só o tamanho.
- **O teto contra outros países**: a OCDE publica o limite de faturamento para o regime
  simplificado e para o IVA (Consumption Tax Trends, a cada dois anos), mas o site dela recusa
  a nuvem (403). Abrir do PC; só então dizer se R$ 4,8 mi é alto.
- **O custo do teto novo do MEI** (LC 238/2026): a lei manda pôr a renúncia nos orçamentos
  de 2027 a 2029, sem o número. Quando sair o DGT do PLOA 2027, o builder pega sozinho o
  previsto; conferir se a linha do MEI subiu.
- **ICMS e ISS**: o custo mostrado é só o federal. Estados e municípios não publicam o
  deles com regularidade e no mesmo método.
- **Optantes no tempo**: as Estatísticas do Simples abrem anos anteriores, mas pedem outra
  volta no formulário (o ano no `Default.aspx`); por ora só a posição do dia.
- **O degrau do teto** (empresa que segura o faturamento para não sair do regime): só em
  estudos de uma vez, fora pela regra.
## Isenção do consumo lá fora (sessão de 26/11/2026)

- **O teto do Simples contra outros países** segue sem comparação: o Consumption Tax Trends da
  OCDE publica o limite de isenção do IVA, não o teto dos regimes simplificados, e os dois não
  se comparam. A tabela "Isenção lá fora" compara só o nanoempreendedor.
- **O limite do nanoempreendedor em 2027**: o teto do MEI desse ano (R$ 110 mil) está no art. 2º
  da LC 238/2026, fora do § 1º que a LC 214 cita. Ver o que o Comitê Gestor regulamentar.
- **Vizinhos**: o relatório só traz os da OCDE (Chile, Colômbia, Costa Rica e México, sem limite
  geral); Argentina, Uruguai e Peru ficam de fora.

## Rótulo de cálculo próprio (sessão de 25/11/2026)

Onde o órgão publica o número e o builder não lê, a peça é oficial e a fonte aponta para a
página do número (Caio, 25/11/2026: *"pode colocar como oficial, mas apontando pro site onde
tá o número"*): reservatórios (painel do ONS), vagas do Caged (página do Novo Caged no MTE) e
saldo das estatais (relatórios da Sest). Ficaram como cálculo próprio:

- **Razão 10/40 (Palma)**: o IBGE dá o índice na Síntese de Indicadores Sociais, mas o site do
  IBGE recusa quem está fora do Brasil; abrir a página do PC e pôr a regra em `links.py`.
- **Reservas contra a dívida de curto prazo**: o BC publica as duas partes (tabelas do setor
  externo, xlsx de out/2026), não a razão.
- Transformações que a fonte não publica prontas (deflacionar, % do PIB em 12 meses, média dos
  núcleos, juro real) seguem como cálculo próprio.

## Indicadores clássicos (sessão de 20/11/2026)

Caio: *"veja se dá pra colocar, se não ficar muito poluído, gráficos ou variações de gráficos
com as métricas que temos, alguns indicadores que economistas usam [...] só os que vc tiver
high ou medium confidente"*; e depois: *"Pode incluir os outros também de média confiança,
faça tudo"*. Entraram os dez (ver o [PROXIMOS-PASSOS](PROXIMOS-PASSOS.md)). Ficou:

- **A despesa sujeita ao limite**, no lugar da despesa total, contra a faixa do arcabouço: o
  número oficial sai no Relatório de Avaliação bimestral (leitura à mão, com prazo).
- **Phillips e Okun com mais anos**: a PNAD Contínua começa em 2012; antes, só emendando a
  PME (outra pesquisa, seis regiões), o que pede dizer a emenda na tela.

Pensados e fora (confiança baixa): a regra de Sahm (calibrada para os EUA, e a PNAD já é
média de três meses), o impulso de crédito (segunda derivada, ruidosa mês a mês), o primário
estrutural (depende do hiato, que é do Laboratório), a curva de Beveridge (não há série
oficial de vagas abertas) e os termos de troca (a fonte é a Funcex, privada, ou o MDIC, só
do PC).

## Achados da revisão das telas (15/11/2026)

Caio: *"toque nas telas, veja se consegue pensar em algo que está faltando ou alguma tela
quebrando [...] que eles encontrem oq estão procurando"*. Corrigido: o menu lateral que
escondia Previsões e Riscos, a busca (palavras de ligação, busca por parte das palavras,
linhas das tabelas curtas, IPCA por grupo, o glossário), o número separado do "%" na quebra
de linha, as frases do PIB dos estados e da Selic, as tabelas no celular (sombra na borda
enquanto há coluna escondida; as que passavam 10 px agora cabem) e a página do glossário
(`#glossario`, no menu e no rodapé). E o que a busca procurava e o painel não tinha (Caio,
15/11/2026: *"coloque os itens que as pessoas procuram e o painel não tem"*): o juro de cada
modalidade das pessoas físicas, do cartão rotativo ao consignado (Crédito › Volume e custo);
o salário mínimo, em reais, e um comparador contra o IPCA no período que a pessoa escolhe,
com os prazos fixos de 1, 5, 10 e 20 anos e desde 1995 e o gráfico do mínimo do início
corrigido pela inflação (Trabalho › Renda); os 15 subitens que mais
pesam no IPCA e a gasolina, a luz e o aluguel em 12 meses (Inflação › Por tipo de preço); e
o IPCA-15 no gráfico dos outros índices. Fica:

- **Estados** (Caio, 15/11/2026: *"anote [...] dos Estados em propostas mas não mexa"*; fica
  para a sessão de Estados):
  - a tela abre no crescimento do PIB de 2024, o número oficial mais novo, com quase dois
    anos (a prévia de 2025 só aparece escolhendo em "até"). Abrir na desocupação do
    trimestre, na prévia de 2025, ou deixar como está?
  - o mapa, a 1280 px, ocupa meia largura e o resto fica vazio; as siglas dos estados
    pequenos (RN, PB, PE, AL, SE, ES, RJ, DF) somem ou se sobrepõem.

## Divulgação e dinheiro (conversa de 01/12/2026)

- **Monetizar: por enquanto não.** Sem público, anúncio rende pouco e põe em dúvida a
  isenção num site de temas politizados; a Fecomercio não publica licença. Se houver público:
  doação (apoia.se, GitHub Sponsors) ou serviço à parte, com o site aberto.
- **Um MCP do sacibras** (ideia do Caio): as perguntas, os números e as séries com fonte e data,
  servidos a quem usa IA. Promissor como vitrine e para ganhar uso, fraco para cobrar já:
  o BC e o IBGE têm API aberta e qualquer um faz um MCP em cima delas. O que só o sacibras tem
  é a curadoria (unidade, fonte, data, "cálculo próprio" dito, a resposta das perguntas).
  Antes de cobrar, medir se alguém usa. Cuidado com a licença: dado privado (`exporta=False`)
  não sai pelo MCP.
- **"Relida em" visível em cada pergunta** (`perguntas.LIDAS_EM` já tem a data).

## Em espera

- **Selo "dado anterior"** na peça mantida (`mantidos` já está no `painel.json`).
- **Tarefa agendada que relê** os relatórios (Caio, 14/11/2026: *"o 3 anote no propostas"*):
  disparada pela issue `releitura` ou por data, lê o PDF, atualiza `relatorios.py`, `leis.py` e
  `leituras.py` e abre PR. Não serve para o que só abre do PC (Planalto); número em imagem no
  PDF pede conferência humana.

## Estatais estaduais, o que ficou de fora (26/11/2026)

O Raio-X do Tesouro traz por empresa também patrimônio líquido, pessoal, empregados,
investimento, setor e dependência. A ficha por empresa entrou em 26/11; ficam o retorno contra o
juro, o bloco das estatais na ficha de cada estado (Estados › Um estado por dentro), o setor na
ficha e o link da carta anual de cada uma. A coluna "Subvenção (anterior)" da edição 2025 está
errada na fonte (R$ 81 bi).

## Tarifa zero, o que ficou de fora (26/11/2026)

Caio: *"coloque oq dá pra mostrar, o resto deixe nos propostas"*. Entrou a pergunta "Quanto
custaria o ônibus de graça?" e, em Impostos › Isenções e subsídios, os gráficos do ônibus de SP
e do Metrô e da CPTM e as tabelas "Hoje e de graça", "Quem paga o ônibus" e "Cidades com
tarifa zero" (números lidos à mão, `relatorios.TARIFA_*`). Ficou:

- **A passagem das linhas concedidas e dos ônibus da EMTU.** ViaQuatro, ViaMobilidade (5, 8, 9,
  15, 17) e TIC Trens levam mais de 600 mi de passageiros por ano; o que o passageiro paga a
  elas passa pela câmara de compensação (ABASP), que não publica. Caminho: as demonstrações de
  cada concessionária (publicação legal) ou o release da Motiva por concessão (fonte privada:
  ler a licença antes). Da EMTU, a recomposição de 2023 e 2024 também não tem valor publicado.
- **O fim de semana na CPTM e nos ônibus da EMTU**: só o Metrô publica a média por dia da
  semana.
- **O Domingão em reais e a demanda que ele trouxe.** A SPTrans diz que ele leva 12 % do
  subsídio (≈ R$ 0,86 bi em 2025), sem dizer a conta; pelo que deixou de entrar de passagem,
  seriam uns R$ 0,25 a 0,3 bi. A prefeitura fala em +33,8 % de passageiros aos domingos no
  primeiro ano (notícia, sem método). Dá para medir com os arquivos diários "Passageiros
  transportados" da SPTrans (um por dia desde 2023, pagantes e gratuidades), mas eles têm
  falhas (dia em dobro, dia que não abre) e ficam 1 a 5 % abaixo do total oficial: pede um
  leitor no builder e uma conferência contra o total do ano. Brasília (domingo grátis desde
  mar/2025): +69 % no ônibus aos domingos, pelo relatório da Câmara Legislativa; o custo do
  primeiro ano (R$ 351 mi) só saiu na imprensa.
- **Maricá e Balneário Camboriú** na tabela das cidades: no Siconfi, o ônibus vem junto de
  trânsito e aeroporto (Maricá, 26.782) ou dentro de Segurança Pública (Balneário, 06.453, só
  visível na matriz MSC). Ler pela MSC (`siconfi/tt/msc_orcamentaria`, classe 6) e conferir.
  Também as leis de cada cidade, que só foram vistas na imprensa (Paranaguá, São Caetano,
  Luziânia, Vargem Grande Paulista), e a série de passageiros antes e depois (só Maricá e
  Paranaguá têm oficial).
- **As cidades no tempo, pelo builder**: o Siconfi responde para qualquer município, mas a
  subfunção 453 se esconde em "Demais Subfunções" de funções diferentes em cada cidade. Um
  leitor da MSC que procure a 453 em qualquer função daria a série de 2019 a 2025 e mais
  cidades (Canoas e Itaboraí, desde 2025; Ibirité, Formosa, Volta Redonda).
- **Quantos passageiros a mais, e o custo deles**: fica fora (previsão). Nas cidades pequenas
  a demanda subiu de 150 % a 390 % (NTU, associação das empresas: não oficial); em SP, no
  domingo, cerca de um terço, com ônibus que estavam parados. No dia útil a frota já está
  cheia.
- **Um número nacional**: a POF 2017-18 dá R$ 60,47 por família por mês com transporte urbano
  (≈ R$ 50 bi por ano em 2018; uns R$ 65 bi a preços de hoje, mesma quantidade de viagens).
  Entra quando sair a POF nova, como cálculo próprio com a faixa.

## Pobreza e IDH no mundo (sessão de 06/12/2026)
- Gini e renda do topo também sem o ano mais novo: só existem nos anos de pesquisa (o PIP não
  estima). Opção: mostrar o último dado de cada país, dito na tela.
- Pobreza multidimensional (MPI, PNUD/Oxford), expectativa de vida e anos de escola do mesmo CSV
  do PNUD, e Palma (10 % do topo contra os 40 % de baixo) do Banco Mundial.

## Juros pagos: estimativa, testada e fora

09/12/2026. O pago do orçamento chega com seis meses de atraso. A estimativa testada mantinha
o último pago de 12 meses sobre a receita de hoje (`divida.estimar_o_pago`, que ficou no código e
saiu da tela; o teste mediu o pago só com a linha "juros", antes da correção entrar). Testado
fora da amostra (origens de 2021 a mai/2026, calibração sem olhar o futuro), nada ganhou dele:
- **Correção do viés** pela mediana do erro: erro médio de 1,93 contra 2,04 pp da receita a 5
  meses, sem significância (t < 1; uns 9 casos independentes a 5 meses, pela sobreposição dos 12
  meses). Piora em 2021–2023 e ajuda em 2024–2026 (o viés foi de −1,4 pp): não é robusta. A
  mediana móvel de 60 meses e o *drift* do pago foram piores.
- **O pago pelos cupons** de NTN-B e NTN-F, do estoque por título do Tesouro Transparente
  (`estoque-da-divida-publica-federal`, 09/2017 a 09/2026) e do IPCA: não fecha com o "juros da
  dívida mobiliária" do orçamento (os cupons cobrem de 50 % a 121 % do pago de 12 meses; em
  ago/2024, 47 contra 122 R$ bi). O resto deve ser a remuneração paga no resgate de LTN, LFT e
  NTN-B Principal, que pede o preço de emissão de cada título (não testado). Usados só para
  projetar a variação, os cupons empatam com o método atual.
- **A faixa** de 10 % a 90 % cobriu de 59 % a 78 % dos erros de 2021 em diante, em todas as
  variantes: no regime de juro alto o erro é maior que no histórico. Por isso a nota não promete
  cobertura.
Relatório e scripts da sessão de 09/12/2026 ficaram fora do repositório. Voltar a isto se o
Tesouro publicar o pago mensal antes do arquivo semestral ou se os leilões e resgates por título
(preço de emissão) entrarem no painel.
