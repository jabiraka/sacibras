import { fileURLToPath } from "node:url";
import { defineConfig } from "vite";
// @ts-expect-error: módulo em JavaScript, sem tipos
import { gerarPaginas } from "./scripts/paginas.mjs";

// O endereço do site no ar, num lugar só: a imagem de compartilhamento (og:image e og:url no
// index.html) pede o endereço completo. Quando o domínio próprio sair (depende do Caio), muda
// aqui e em `anterior.SITE`, no builder.
const ENDERECO = "https://jabiraka.github.io/sacibras/";

// base relativa: o mesmo build serve no GitHub Pages (/sacibras/) e num domínio próprio.
export default defineConfig({
  base: "./",
  build: { target: "es2022", chunkSizeWarningLimit: 900 },
  server: { port: 5173 },
  // O mesmo endereço, sem o https://, no crédito escrito nas imagens dos gráficos.
  define: { __ENDERECO__: JSON.stringify(ENDERECO.replace(/^https?:\/\//, "").replace(/\/$/, "")) },
  plugins: [
    {
      name: "endereco-do-site",
      transformIndexHtml: (html) => html.replaceAll("%ENDERECO%", ENDERECO),
    },
    {
      // Uma página por pergunta, para o Google e o cartão do link (scripts/paginas.mjs).
      name: "paginas-das-perguntas",
      apply: "build",
      closeBundle: () =>
        gerarPaginas({ dist: fileURLToPath(new URL("./dist", import.meta.url)), endereco: ENDERECO }),
    },
  ],
});
