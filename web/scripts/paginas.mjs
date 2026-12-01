// Uma página estática por pergunta, no fim do `vite build` (plugin em vite.config.ts), para o
// Google e para o cartão do X e do WhatsApp (Caio, 01/12/2026). O site é uma página só e mora
// no "#", que o Google ignora e o cartão do link não lê: `pergunta/<id>/index.html` é o
// index.html com o título, a descrição e a imagem da pergunta, e a resposta já escrita no HTML.
// Quem abre a página no navegador cai no site de sempre (`#pergunta/<id>`), sem recarregar.
//
// Também gravados: `og/<id>.png` (a imagem do cartão, com a pergunta; precisa do Chromium do
// Playwright, e sem ele fica a imagem geral), `sitemap.xml` e `robots.txt`.

import { existsSync } from "node:fs";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

/** O texto escapado para ir dentro do HTML ou de um atributo. */
function esc(texto) {
  return String(texto)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

/** Até `n` letras, cortado na palavra, com reticências. */
function curto(texto, n) {
  if (texto.length <= n) return texto;
  return `${texto.slice(0, n).replace(/\s+\S*$/, "")}…`;
}

/** Troca o `content` (ou o `href`) da marca que casa com `seletor` no HTML. */
function trocar(html, padrao, valor) {
  if (!padrao.test(html)) throw new Error(`paginas: não achei ${padrao} no index.html`);
  return html.replace(padrao, (_, antes, depois) => `${antes}${esc(valor)}${depois}`);
}

/** O miolo que já vem escrito: a pergunta, a resposta, as explicações e a conclusão. O script
 *  do site troca tudo pela tela de sempre; quem não roda JavaScript lê isto. */
function miolo(q) {
  const blocos = q.blocos
    .map((b) => `<li><strong>${esc(b.titulo)}</strong> ${esc(b.texto)}</li>`)
    .join("");
  const fecho = q.conclusao ? `<p><strong>Juntando as peças.</strong> ${esc(q.conclusao)}</p>` : "";
  return (
    `<section class="secao pergunta-aberta"><header class="secao-topo"><h2>${esc(q.titulo)}</h2></header>` +
    `<div class="secao-corpo"><p class="secao-resumo">${esc(q.resposta)}</p>` +
    `<ol>${blocos}</ol>${fecho}</div></section>`
  );
}

function pagina(base, q, endereco, imagem) {
  const url = `${endereco}pergunta/${q.id}/`;
  const titulo = `${q.titulo} · sacibras`;
  const descricao = curto(q.resposta, 200);
  let html = base;
  // Os endereços relativos (./assets, data/) continuam contando da raiz do site.
  html = html.replace(/<head>/, '<head>\n    <base href="../../" />');
  html = html.replace(/<title>[^<]*<\/title>/, `<title>${esc(titulo)}</title>`);
  html = trocar(html, /(<meta\s+name="description"\s+content=")[^"]*(")/, descricao);
  html = trocar(html, /(<meta property="og:title" content=")[^"]*(")/, titulo);
  html = trocar(html, /(<meta\s+property="og:description"\s+content=")[^"]*(")/, descricao);
  html = trocar(html, /(<meta property="og:url" content=")[^"]*(")/, url);
  html = trocar(html, /(<meta property="og:image" content=")[^"]*(")/, imagem);
  html = trocar(html, /(<meta property="og:image:alt" content=")[^"]*(")/, q.titulo);
  html = html.replace(
    /<meta property="og:type" content="website" \/>/,
    `<meta property="og:type" content="article" />\n    <link rel="canonical" href="${esc(url)}" />`,
  );
  // Antes de tudo: o endereço vira o do site (`#pergunta/<id>`), e o roteador abre a pergunta.
  html = html.replace(
    /<\/title>/,
    `</title>\n    <script>history.replaceState(null, "", "./#pergunta/${q.id}");</script>`,
  );
  html = html.replace(
    /<main class="miolo" id="conteudo"><\/main>/,
    `<main class="miolo" id="conteudo">${miolo(q)}</main>`,
  );
  return html;
}

async function chromium() {
  try {
    return (await import("playwright")).chromium;
  } catch {
    try {
      // Instalado fora do projeto (global, achado pelo NODE_PATH), como no Actions.
      return createRequire(import.meta.url)("playwright").chromium;
    } catch {
      return null;
    }
  }
}

/** A imagem do cartão de cada pergunta (1200×630), no desenho do og.png geral. */
async function imagens(perguntas, dist) {
  const navegador = await (await chromium())?.launch().catch(() => null);
  if (!navegador) {
    console.warn("paginas: sem o Chromium do Playwright; o cartão das perguntas usa og.png");
    return false;
  }
  const raiz = fileURLToPath(new URL("..", import.meta.url));
  const woff2 = await readFile(
    join(raiz, "node_modules/@fontsource-variable/geist/files/geist-latin-wght-normal.woff2"),
  );
  const geist = `data:font/woff2;base64,${woff2.toString("base64")}`;
  await mkdir(join(dist, "og"), { recursive: true });
  try {
    const aba = await navegador.newPage({ viewport: { width: 1200, height: 630 } });
    for (const q of perguntas) {
      await aba.setContent(cartao(q.titulo, geist), { waitUntil: "load" });
      await aba.evaluate(() => document.fonts.ready);
      await aba.screenshot({ path: join(dist, "og", `${q.id}.png`) });
    }
  } finally {
    await navegador.close();
  }
  return true;
}

function cartao(titulo, geist) {
  // A letra diminui com a pergunta, para caber em até três linhas.
  const tamanho = titulo.length > 60 ? 64 : titulo.length > 38 ? 76 : 88;
  return `<!doctype html><meta charset="utf-8"><style>
@font-face { font-family: "Geist"; src: url("${geist}") format("woff2"); font-weight: 100 900; }
html, body { margin: 0; }
body { width: 1200px; height: 630px; overflow: hidden; position: relative; background: #f4f2e8;
  font-family: "Geist", sans-serif; color: #14261c; }
.luz { position: absolute; border-radius: 50%; filter: blur(90px); }
.marca { position: absolute; left: 96px; top: 84px; display: flex; align-items: center; gap: 20px;
  font-size: 40px; font-weight: 600; letter-spacing: -1px; }
.marca svg { width: 84px; height: 84px; }
h1 { position: absolute; left: 96px; right: 96px; top: 220px; margin: 0; font-size: ${tamanho}px;
  font-weight: 600; letter-spacing: -0.04em; line-height: 1.05; }
.pe { position: absolute; left: 96px; bottom: 64px; font-size: 28px; color: rgb(20 38 28 / 72%); }
.traco { position: absolute; left: 96px; bottom: 118px; width: 64px; height: 5px; border-radius: 3px;
  background: #00853a; }
</style>
<i class="luz" style="left:-160px;top:-200px;width:540px;height:540px;background:#0e9f55;opacity:.3"></i>
<i class="luz" style="left:980px;top:130px;width:400px;height:400px;background:#ffd400;opacity:.16"></i>
<i class="luz" style="left:320px;top:460px;width:480px;height:480px;background:#1f4fb8;opacity:.2"></i>
<div class="marca"><svg viewBox="0 0 48 48"><polygon points="24,3 45,24 24,45 3,24" fill="#ffd400"/>
<circle cx="24" cy="24" r="10.5" fill="#0b2a6f"/><polyline points="15.5,27.5 20.5,24 24.5,26 32.5,19.5"
fill="none" stroke="#fff" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/></svg>sacibras</div>
<h1>${esc(titulo)}</h1>
<i class="traco"></i>
<div class="pe">A resposta com o dado oficial, a fonte e a data.</div>`;
}

export async function gerarPaginas({ dist, endereco }) {
  const arquivo = join(dist, "data", "perguntas.json");
  if (!existsSync(arquivo)) {
    console.warn("paginas: sem data/perguntas.json (rode o builder); nenhuma página gerada");
    return;
  }
  const { perguntas } = JSON.parse(await readFile(arquivo, "utf8"));
  const base = await readFile(join(dist, "index.html"), "utf8");
  const comImagem = await imagens(perguntas, dist);
  for (const q of perguntas) {
    const imagem = comImagem ? `${endereco}og/${q.id}.png` : `${endereco}og.png`;
    const pasta = join(dist, "pergunta", q.id);
    await mkdir(pasta, { recursive: true });
    await writeFile(join(pasta, "index.html"), pagina(base, q, endereco, imagem));
  }
  const hoje = new Date().toISOString().slice(0, 10);
  const enderecos = [endereco, ...perguntas.map((q) => `${endereco}pergunta/${q.id}/`)];
  await writeFile(
    join(dist, "sitemap.xml"),
    '<?xml version="1.0" encoding="UTF-8"?>\n' +
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      enderecos.map((u) => `  <url><loc>${esc(u)}</loc><lastmod>${hoje}</lastmod></url>`).join("\n") +
      "\n</urlset>\n",
  );
  // Só vale na raiz do domínio: no github.io, o sitemap vai à mão no Search Console.
  await writeFile(join(dist, "robots.txt"), `User-agent: *\nAllow: /\nSitemap: ${endereco}sitemap.xml\n`);
  console.log(`paginas: ${perguntas.length} perguntas${comImagem ? ", com imagem" : ""}`);
}
