# Emendas parlamentares: proposta de tela (29/11/2026)

**Feita a v1 em 29/11/2026.** O que mudou do desenho: no lugar do ranking por parlamentar, a
soma **por partido** (Caio: *"ache uma fonte para ligar o valor por partido ao invés do
parlamentar"*), com o partido mais recente de cada um nas APIs da Câmara e do Senado
(`fontes/parlamentares.py`; casa 98,6 % do valor de 2025, e o corte do nome do suplente resolve
quase todo o resto). A cota não é igual para todos: a Constituição (art. 166, § 9º-A) dá 1,55 %
da RCL aos deputados e 0,45 % aos senadores. "Sem autor identificado" saiu dos números: em 2025
é só cerca de 2 % do pago. Não entraram: cartões, municípios por habitante e o Pix pelo
Transferegov.

Pedido do Caio (29/11/2026): *"pra onde vai emendas parlamentares? [...] quais parlamentares
recebem mais emendas? Ou só info por Estado/cidade?"*; depois: *"só desenhe e faça uma proposta
de como ficaria no site, sem implementar"*. Este documento é o desenho. A e B decididas (seção 6); a
implementação espera o C, quando.

## 1. A fonte (testada em 29/11/2026)

**Portal da Transparência (CGU)**, download aberto, sem chave:
`https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/emendas-parlamentares/EmendasParlamentares.zip`
(a página `portaldatransparencia.gov.br/download-de-dados/emendas-parlamentares/UNICO` redireciona
para lá). Zip de 47 MB (cerca de 460 MB aberto), um arquivo só com 2014 a 2026, gerado em 26/11/2026.
CSV com `;`, vírgula decimal, **cp1252**. No Windows, o `curl` pede `--ssl-no-revoke`.

| Arquivo | Linhas | Para quê |
|---|---|---|
| `EmendasParlamentares.csv` | 95 mil | uma linha por emenda: ano **da emenda**, tipo, autor (nome e código), localidade (texto, cód. IBGE do município e da UF), função/subfunção/programa/ação, empenhado, liquidado, pago, restos a pagar |
| `EmendasParlamentares_PorFavorecido.csv` | 838 mil | pagamento por **mês** (`Ano/Mês`), favorecido (CNPJ, natureza jurídica, UF, município), valor recebido |
| `..._PlanodeTrabalhoTransferenciasEspeciais.csv` | — | emendas Pix: beneficiário, plano de ação, objeto, situação |
| `..._Convenios.csv`, `..._Parcerias.csv`, `..._PlanodeTrabalhoParcerias.csv` | — | convênios e parcerias (fora da v1) |

O que o arquivo **não** tem: partido e UF do autor (cruzar com a API da Câmara,
`dadosabertos.camara.leg.br/api/v2/deputados`, e a do Senado); a sigla RP (os tipos vêm em texto:
"Individual com Finalidade Definida", "Individual Transferências Especiais", "Bancada",
"Comissão", "Relator"). O autor vem como **"Sem informação"** em 16 mil linhas e como
"RELATOR GERAL" em 2,2 mil.

**Transferegov** (emendas Pix), `https://api.transferegov.gestao.gov.br/transferenciasespeciais/`
(PostgREST, sem chave): plano de ação (beneficiário, parlamentar, área, custeio e investimento),
executor, plano de trabalho e situação, pagamentos. O uso final no município aparece só em texto
livre (objeto, metas, relatório de gestão). Fica para a v2.

**API do Portal**: exige chave (`chave-api-dados`, cadastro por e-mail). O zip basta; a API não
entra.

**Licença**: dado de governo, sem licença formal. Os termos de uso citam a LAI e deixam usar os
dados "da forma que melhor lhe convier". Não entra em `licencas.py` (é governo), mas ganha regra em
`links.py`.

**Risco do Actions**: o Portal fica atrás de CloudFront com AWS WAF. Testar de um runner antes de
contar com ele. Se recusar, a seção usa o `anterior` como as outras e o zip se baixa do PC, como a
malha.

**Ordem de grandeza** (conta do agente sobre o CSV de 26/11; **conferir contra o SIGA Brasil ou o
RTN antes de publicar**):

- Pago no ano, pelo mês do pagamento: R$ 39,3 bi em 2024, R$ 43,5 bi em 2025 e R$ 39,2 bi em 2026,
  até novembro.
- Por tipo, em 2025: individual R$ 17,3 bi; Pix R$ 6,9 bi; bancada R$ 9,8 bi; comissão R$ 8,6 bi;
  relator R$ 0,9 bi (são restos do RP9).
- Por ano da emenda, o empenhado: R$ 44,8 bi em 2024, R$ 47,1 bi em 2025 e R$ 42,0 bi em 2026.

**Regra das séries**: "pago no ano" sai do arquivo por favorecido (`Ano/Mês`), que é caixa e bate
com o calendário do RTN. "Empenhado" e "para quê" saem do arquivo principal (ano da emenda). A tela
diz qual dos dois está usando.

## 2. A pergunta (a entrada)

**"Para onde vão as emendas parlamentares?"** (palavras: emenda, emenda Pix, transferência
especial, orçamento secreto, RP9, emenda de bancada, emenda de comissão, deputado, senador).

Resposta curta (rascunho, números a conferir):

> Em 2025, o governo pagou cerca de R$ 43 bi indicados por deputados e senadores, perto de X % do
> gasto que não é obrigatório. Saúde leva a maior parte. Por habitante, vai mais aos estados
> pequenos. Um sexto do valor ainda não tem autor identificado.

Até 3 números: pago no ano · % do discricionário · % sem autor identificado.

Explicações, nesta ordem (cada uma copiada dos Dados, com data e fonte):

1. **Quanto é e desde quando cresceu.** Gráfico: pago por ano, 2014–2026, empilhado por tipo, com a
   variante "% do discricionário". Comparação: a própria história e o discricionário do RTN.
2. **Quem indica.** Os tipos em uma frase cada. A individual é cota igual por parlamentar (o
   número sai da Constituição lida: art. 166, §§ 9º a 12, e o ADCT). Bancada e comissão são
   coletivas. Número: quanto saiu com autor "Sem informação" ou "Relator geral". Tabela atrás do
   clique: os tipos por ano.
3. **Para quê.** Gráfico em pontos por função (saúde, urbanismo, assistência, agricultura...) no
   último ano completo. Dito ao lado: estes dados não medem se a obra ou o serviço saiu.
4. **Para onde.** O mapa "emendas pagas por habitante" copiado de Estados. Tabela atrás do clique:
   os 20 municípios que mais recebem por habitante e os 20 que menos recebem, com a população.
5. **O Pix.** Quanto vai como transferência especial, que entra no caixa da prefeitura sem
   finalidade definida na origem. O que a lei passou a exigir (plano de trabalho, desde a decisão do
   STF de 2024 e a LC 210/2024, **a ler**). Na v2: quanto tem plano de trabalho aprovado, pelo
   Transferegov.

Juntando as peças: degrau "o dado mostra" para quanto, para quê e para onde. A pergunta "isso é
bom ou ruim" fica em aberto: estes dados não medem qualidade do gasto nem compra de voto, e a tela
diz isso.

**Onde ela mora**: o tema "Governo: dívida e gasto" está cheio (6 de 6). Ver a decisão A.

## 3. Nos Dados

Contas públicas tem as duas seções no teto de cinco partes. A proposta não abre parte nova:
**as emendas entram em "Receita e gasto" (`fiscal`), atrás do gráfico de obrigatória ×
discricionária**, no `AGRUPAR`, e contam como uma peça só no orçamento.

```
Contas públicas › Receita e gasto
┌──────────────────────────────────────────────────────────────┐
│ Gráfico: [Obrigatória e discricionária ▾]                     │
│          ├ Obrigatória e discricionária (já existe)           │
│          ├ Emendas parlamentares por tipo        ← novo       │
│          ├ Emendas por função                    ← novo       │
│          └ Quem indica mais (parlamentares)      ← decisão B  │
│ Ver em: [R$ bi de hoje ▾] [% do discricionário]              │
│ "Em 2025, R$ 43,5 bi, o maior valor desde 2014." (manchete)  │
│  ▇▇▇▇▇▇▇▇▇▇▇▇▇▇▇▇▇▇▇  barras empilhadas: individual, Pix,    │
│                        bancada, comissão, relator            │
│ Fonte: Portal da Transparência (CGU), emendas parlamentares,  │
│ pago por mês do pagamento. PNG · Copiar · CSV                │
└──────────────────────────────────────────────────────────────┘
  Tabelas (atrás do clique): [Emendas por tipo e ano ▾]
                              └ Municípios que mais recebem por habitante
```

**Peças:**

| id | Tipo | Conteúdo |
|---|---|---|
| `emendas-por-tipo` | gráfico, série no tempo | pago por ano e tipo, 2014–2026. Variantes: R$ bi de hoje (IPCA) e % do discricionário (RTN). Manchete automática. |
| `emendas-por-funcao` | gráfico em pontos (`pontos.ts`) | último ano completo, por função. Lista "Ano". |
| `emendas-autores` | gráfico em pontos | depende da decisão B |
| `emendas-tipos-tabela` | tabela | tipo × ano: empenhado e pago |
| `emendas-municipios` | tabela | top e fim por habitante (população: estimativa do IBGE pelo SIDRA) |

**Estados**: métrica nova `emendas_per_capita` ("Emendas pagas por habitante", R$, grupo fiscal),
um `MetricaEstados` em `secoes/estados.py`, que já vai ao mapa, ao ranking, às duas métricas e à
tabela. Linhas com localidade "Nacional" ou "MÚLTIPLO" ficam fora e o total delas vai na nota. O
par natural no gráfico de duas métricas é com o FPE por habitante, que já existe.

**Glossário** (`glossario.py`): emenda parlamentar, emenda individual, emenda de bancada, emenda de
comissão, emenda de relator (RP9), transferência especial (emenda Pix), empenhado, restos a pagar
(se ainda não houver).

**Busca** (`busca.py`): sinônimos "orçamento secreto" → RP9 e "emenda Pix" → transferência
especial. `OUTRAS_LINGUAS`: "earmarks", "enmiendas parlamentarias", "amendements parlementaires".

**Painel de alerta**: não entra. Não há régua de "ruim" para emenda.

## 4. Código (para quem implementar)

- `builder/src/sacibras/fontes/cgu_emendas.py`: baixa o zip uma vez por build (cache em disco no
  desenvolvimento), lê os dois CSVs em cp1252 e **agrega já na leitura** (ano × tipo, ano × função,
  ano × UF, ano × município, ano × autor). Os 460 MB não podem ir para a memória como lista de
  linhas: use `csv` em fluxo e dicionários de somas.
- `builder/src/sacibras/secoes/emendas.py`: monta as peças da seção 3. Entra no assunto
  `fiscal` por `juntos.py`, como as outras seções que compõem um assunto.
- `organizacao.py`: as peças em `PARTES["fiscal"]` › `gasto` e o `AGRUPAR`.
- `links.py`: regra para `dadosabertos-download.cgu.gov.br` e `portaldatransparencia.gov.br`.
- `perguntas.py`: a pergunta, `TEMA_DE`, `LIDAS_EM` e o prazo em `leituras.py`.
- `leis.py`: a cota das individuais e a regra do Pix, lidas na norma (art. 166 da CF, ADCT,
  LC 210/2024), com o trecho no comentário.
- Testes: um CSV pequeno de fixture em cp1252 com "Sem informação", "Nacional", "MÚLTIPLO" e
  decimal com vírgula.
- Conferência antes de publicar: o total pago em 2024 contra o SIGA Brasil ou o RTN, com a diferença
  dita no comentário.

## 5. Fases

1. **v1**: fonte, gráfico por tipo, por função, tabela de tipos, métrica de Estados e a pergunta
   com as explicações 1 a 4.
2. **v1.1**: municípios por habitante (pede população por município) e a decisão B.
3. **v2**: o Pix pelo Transferegov (situação do plano de trabalho) e a explicação 5 completa.

## 6. Decisões do Caio

**Decididas em 29/11/2026** (Caio: *"Sim, as recomendadas"*): **A**, juntar as duas perguntas
sobre estatais numa só e usar a vaga para as emendas; **B**, só o pago das emendas individuais
por autor, sem partido, dizendo que a cota é igual para todos. Falta a **C**.

**A. Onde mora a pergunta** (o tema "Governo: dívida e gasto" está em 6 de 6). Opções:

- **(recomendada)** Juntar "As estatais dão lucro ou prejuízo?" e "Vale manter as estatais?" numa
  pergunta só, porque a segunda já mostra o caixa da primeira. Isso abre a vaga.
- Tema novo, "Orçamento e Congresso", que começa só com esta e fica pronto para a LDO e a
  tramitação.
- Tirar "Quanto custaria o ônibus de graça?" do tema e levá-la a outro.

**B. Ranking por parlamentar.** O dado existe (nome e código do autor). Partido e UF pedem cruzar
com a Câmara e o Senado. Ressalvas que a tela teria de dizer: a individual é cota igual, então o
ranking dela quase não varia no empenhado e só mostra quem conseguiu **pagar** mais; bancada,
comissão e relator não têm um dono só. Opções:

- **(recomendada)** Mostrar só o "pago das individuais por autor", em pontos, sem partido, com a
  frase "a cota é igual para todos; a diferença é o que já foi pago".
- Mostrar com partido e UF (cruzamento com a Câmara e o Senado).
- Não mostrar nomes, só o agregado.

**C. Quando.** A fonte funciona do PC. Implementar antes ou depois do que está no
PROXIMOS-PASSOS?
