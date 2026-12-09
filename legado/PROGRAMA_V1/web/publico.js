// ASTRAL · versão PÚBLICA para celular (GitHub Pages). Só é carregado no pacote do GitHub (construir_github.py).
// O mesmo motor Python do programa do PC roda aqui dentro do navegador (Pyodide). Nada vai para servidor:
// os dados da pessoa ficam no IndexedDB DO PRÓPRIO NAVEGADOR. O grafo/aprendizado existe por baixo do sistema, mas não aparece (nem se baixa) aqui.
window.ASTRAL_PUBLICO = true;
(function () {
  const CFG = window.ASTRAL_CFG || {};
  const PYODIDE = CFG.pyodide || "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
  const $ = s => document.querySelector(s);
  let py = null, pronto = null, fila = Promise.resolve();

  function aviso(msg, sub) {
    const el = $("#carregando"); if (!el) return;
    el.classList.add("on"); el.querySelector("span").innerHTML = msg + (sub ? `<br><small style="opacity:.75">${sub}</small>` : "");
  }
  function fim() { const el = $("#carregando"); if (el) el.classList.remove("on"); }

  async function iniciar() {
    aviso("Preparando o ASTRAL no seu celular…", "primeira vez: baixa o motor de cálculo (uns 10 MB); nas próximas abre mais rápido");
    if (!window.loadPyodide) {
      await new Promise((ok, no) => { const s = document.createElement("script"); s.src = PYODIDE + "pyodide.js"; s.onload = ok; s.onerror = () => no(new Error("Sem internet para baixar o motor de cálculo. Conecte e abra de novo.")); document.head.appendChild(s); });
    }
    py = await loadPyodide({ indexURL: PYODIDE });
    aviso("Carregando o programa…", "só uma vez por visita");
    const resp = await fetch((CFG.pacote || "publico/astral_pacote.zip") + "?v=" + (CFG.versao || "1"));
    if (!resp.ok) throw new Error("Pacote do ASTRAL não encontrado.");
    py.unpackArchive(await resp.arrayBuffer(), "zip", { extractDir: "/home/pyodide/app" });
    py.FS.mkdirTree("/dados");
    py.FS.mount(py.FS.filesystems.IDBFS, {}, "/dados");
    await new Promise((ok, no) => py.FS.syncfs(true, e => e ? no(e) : ok()));     // traz do navegador os dados salvos antes
    await py.runPythonAsync(`
import sys
sys.path.insert(0, "/home/pyodide/app")
from astral import api_web
api_web.criar("/dados")
`);
    fim();
  }
  pronto = iniciar().catch(e => { aviso("Não foi possível abrir: " + e.message, "Recarregue a página."); throw e; });

  async function salvar() { await new Promise((ok, no) => py.FS.syncfs(false, e => e ? no(e) : ok())); }

  // o app.js chama isto no lugar do fetch ao servidor do PC
  window.ASTRAL_API = function (rota, corpo) {
    fila = fila.then(async () => {            // uma conta por vez (celular fraco), na ordem
      await pronto;
      await new Promise(r => setTimeout(r, 0));   // deixa a rodinha aparecer antes da conta
      const r = JSON.parse(py.globals.get("api_web").chamar(rota, JSON.stringify(corpo || {})));
      if (r.erro) throw new Error(r.erro);
      await salvar();
      return r.ok;
    });
    return fila;
  };

  // ---- apagar tudo deste navegador
  window.astralApagarTudo = async function () {
    if (!confirm("Apagar TODOS os mapas e o histórico salvos neste navegador? Não dá para desfazer.")) return;
    await pronto; indexedDB.deleteDatabase("/dados"); try { localStorage.removeItem("astral_modo"); } catch (e) { /* sem armazenamento */ }
    location.reload();
  };
})();
