// O contador de visitas (Caio, 01/12/2026): GoatCounter, sem cookie e sem guardar quem visita.
// O site mora no "#", então cada troca de tela conta como uma página ("/#pergunta/divida").
// Fora do ar (localhost, prévia) não conta nada. A conta é a do código abaixo em goatcounter.com.

const CONTADOR = "https://sacibras.goatcounter.com/count";

interface GoatCounter {
  no_onload?: boolean;
  count?: (o: { path: string }) => void;
}

declare global {
  interface Window {
    goatcounter?: GoatCounter;
  }
}

function caminho(): string {
  return `${location.pathname}${location.hash || ""}`;
}

export function ligarVisitas(): void {
  const local = location.hostname === "localhost" || /^[\d.:[\]]*$/.test(location.hostname);
  if (!CONTADOR || local) return;
  window.goatcounter = { no_onload: true };
  const contar = (): void => window.goatcounter?.count?.({ path: caminho() });
  const s = document.createElement("script");
  s.async = true;
  s.src = "https://gc.zgo.at/count.js";
  s.dataset.goatcounter = CONTADOR;
  s.addEventListener("load", contar);
  document.head.append(s);
  window.addEventListener("hashchange", contar);
}
