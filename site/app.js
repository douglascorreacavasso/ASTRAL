// ASTRAL · interface. As telas vêm prontas do programa (fragmentos HTML); aqui só navegação e envio de formulários.
const ABAS = [["inicio", "Início"], ["pessoas", "Pessoas"], ["mapa", "Mapa"], ["aspectos", "Aspectos"], ["leitura", "Leitura"], ["areas", "Áreas no tempo"],
  ["tecnicas", "Técnicas e cruzamento"], ["dia_alvo", "Dia alvo"], ["ano", "Ano"], ["lugares", "Lugares"], ["transitos", "Trânsitos"], ["coisas", "Coisas e eventos"], ["dia_hora", "Dia e hora"], ["tradicoes", "Outras tradições"], ["taro", "Tarô"], ["aulas", "Aulas"], ["exercicios", "Exercícios"], ["retorno", "Retorno"], ["grafo", "Grafo"], ["config", "Config."], ["ajuda", "Ajuda F1"]];
let pessoa = null, abaAtual = "entrada", nomes = false;
// 01/12: modo simples ou profissional (escolhido na primeira tela; lembrado entre aberturas)
let modo = ""; try { modo = localStorage.getItem("astral_modo") || ""; } catch (e) { /* sem armazenamento */ }
const ABAS_SIMPLES = [["entrada", "Novo mapa"], ["resultado", "Meu mapa"], ["dia_hora", "Perguntar ao céu"], ["tecnicas", "Técnicas"], ["aulas", "Aulas"], ["exercicios", "Exercícios"], ["ajuda", "Ajuda F1"]];
function abasDoModo() { return modo === "simples" ? ABAS_SIMPLES : [["entrada", "Entrada"], ["resultado", "Mapa pronto"]].concat(ABAS); }
function definirModo(m) {
  modo = m || ""; try { localStorage.setItem("astral_modo", modo); } catch (e) { /* sem armazenamento */ }
  document.body.classList.toggle("m-simples", modo === "simples");
}
const $ = s => document.querySelector(s);

function aviso(msg, tipo) {
  const a = $("#aviso"); a.textContent = msg; a.className = tipo || ""; a.style.display = "block";
  clearTimeout(aviso.t); aviso.t = setTimeout(() => a.style.display = "none", 5000);
}
async function api(rota, corpo) {
  if (window.ASTRAL_API) return carregando(() => window.ASTRAL_API(rota, corpo));      // versão do GitHub/celular: o motor roda no navegador (publico.js)
  const r = await fetch(rota, { method: "POST", body: JSON.stringify(corpo || {}) });
  const j = await r.json().catch(() => ({ erro: "resposta inválida" }));
  if (!r.ok) throw new Error(j.erro || "erro");
  return j;
}
function montarAbas() {
  $("#abas").innerHTML = abasDoModo().map(([k, t]) => `<button data-acao="aba" data-aba="${k}" class="${k === abaAtual ? "on" : ""}">${t}</button>`).join("");
}
async function aba(nome, extra) {
  try {
    abaAtual = nome; montarAbas();
    const j = await api("/api/astral/aba", { aba: nome, pessoa, extra: Object.assign({ nomes, modo: modo || "simples" }, extra || {}) });
    pessoa = j.pessoa; $("#quem").textContent = j.pessoa_nome; $("#conteudo").innerHTML = j.html;
    if (j.status) $("#status").innerHTML = j.status;
    $("#conteudo").scrollTop = 0; window.scrollTo(0, 0);
    baloes();
    if (nome === "ajuda" && !window.ASTRAL_PUBLICO && window.montarPainelCelular) {
      const cx = document.createElement("div"); cx.id = "caixaCelular"; $("#conteudo").appendChild(cx);
      window.montarPainelCelular(cx, () => api("/api/astral/acao", { acao: "celular_info" }).catch(() => { cx.remove(); return new Promise(() => {}); }));      // no celular a ação volta 403: some o painel
    }
    if (nome === "entrada" && window.entradaIniciar) window.entradaIniciar();
    const fa = $("#conteudo form[data-auto]"); if (fa) { fa.removeAttribute("data-auto"); fa.requestSubmit(); }
  } catch (e) { aviso(e.message, "erro"); }
}
function campos(form, submitter) {
  const o = {};
  new FormData(form).forEach((v, k) => { o[k] = v; });
  form.querySelectorAll("input[type=checkbox]").forEach(c => { o[c.name] = c.checked; });
  if (submitter && submitter.name) o[submitter.name] = submitter.value;
  return o;
}
// 06/12: rodinha de carregando (celulares fracos demoram nas contas). Aparece depois de 250 ms e some sozinha.
async function carregando(fn) {
  const el = $("#carregando"); let t = setTimeout(() => el && el.classList.add("on"), 250);
  try { return await fn(); } finally { clearTimeout(t); el && el.classList.remove("on"); }
}
async function acao(nome, corpo) { return api("/api/astral/acao", Object.assign({ acao: nome, pessoa }, corpo)); }

document.addEventListener("click", async ev => {
  const b = ev.target.closest("button[data-acao]"); if (!b) return;
  const a = b.dataset.acao;
  try {
    if (a === "aba") return aba(b.dataset.aba);
    if (a === "abrir_pessoa") { pessoa = b.dataset.id; if (!modo) definirModo("simples"); return aba("resultado"); }
    if (a === "trocar_modo") { definirModo(""); return aba("entrada"); }
    if (a === "parceiro") return aba("entrada", { parceiro: true });
    if (a === "apagar_pessoa") {
      if (!confirm("Apagar esta pessoa? O perfil some; os retornos ficam só com um código. Não dá para desfazer.")) return;
      await acao("apagar_pessoa", { id: b.dataset.id }); if (pessoa === b.dataset.id) pessoa = null; aviso("Pessoa apagada.", "ok"); return aba("pessoas");
    }
    if (a === "frase") { const j = await acao("frase", { fid: b.dataset.fid, bom: b.dataset.bom === "1" }); aviso("Anotado. Novo peso da frase: " + j.peso.toFixed(2), "ok"); return; }
    if (a === "enviar_cmp19") { const j = await acao("enviar_cmp19", { id: b.dataset.id }); aviso("Faixa entregue para a agenda única (CMP 19): " + j.arquivo, "ok"); b.disabled = true; return; }
    if (a === "copiar") { const t = b.closest(".caixa,main,body").querySelector(".modo-txt"); if (t) { try { await navigator.clipboard.writeText(t.innerText); aviso("Texto copiado. É só colar no WhatsApp.", "ok"); } catch (e) { const r = document.createRange(); r.selectNodeContents(t); getSelection().removeAllRanges(); getSelection().addRange(r); aviso("Selecionei o texto: use Copiar do celular.", "ok"); } } return; }
    if (a === "exemplo") { const t = $("#conteudo textarea[name=pergunta]"); if (t) { t.value = b.dataset.txt; t.focus(); } return; }
    if (a === "baloes") { return baloes(b.dataset.liga === "1"); }
    if (a === "desfazer_retorno") { const j = await acao("desfazer_retorno"); aviso("Retorno desfeito: " + j.desfeito, "ok"); return aba("retorno"); }
  } catch (e) { aviso(e.message, "erro"); }
});
document.addEventListener("submit", async ev => {
  const f = ev.target.closest("form[data-acao]"); if (!f) return;
  ev.preventDefault();
  const a = f.dataset.acao, d = campos(f, ev.submitter);
  try {
    if (a === "aba") return aba(f.dataset.aba, d);
    if (a === "ir_dia_hora") return aba("dia_hora", d);
    if (a === "salvar_pessoa") { const j = await acao("salvar_pessoa", { dados: d }); pessoa = j.pessoa; aviso("Pessoa salva.", "ok"); return aba("mapa"); }
    if (a === "calcular_dia_hora") { const j = await carregando(() => acao("calcular_dia_hora", { dados: d })); $("#resposta_dh").innerHTML = j.html; return; }
    if (a === "perguntar") { const j = await carregando(() => acao("perguntar", { dados: d })); const r = $("#resposta_pq"); r.innerHTML = j.html; r.scrollIntoView({ behavior: "smooth", block: "start" }); return; }
    if (a === "gravar_retorno") {
      const n = f.querySelectorAll("tr").length - 1, r = [];
      for (let i = 0; i < n; i++) { const x = f.querySelector(`input[name=r${i}]:checked`); if (!x) { aviso("Responda todas as frases.", "erro"); return; } r.push(x.value); }
      const j = await acao("gravar_retorno", { id: f.dataset.id, respostas: r });
      aviso(j.controle ? `Frase de controle: "${j.controle}" — você marcou "${j.respondeu}".` : "Retorno gravado.", "ok"); return aba("retorno");
    }
    if (a === "salvar_config") { await acao("salvar_config", { dados: d }); nomes = !!d.nomes; aviso("Configurações salvas.", "ok"); return; }
    if (a === "exportar") { const j = await acao("exportar", { dados: d }); $("#exp").innerHTML = `<p>${j.arquivos.length} arquivos em <code>${j.pasta}</code></p>` + (j.pulados.length ? `<p class="aviso">Não gerado: ${j.pulados.join("; ")}</p>` : ""); return; }
  } catch (e) { aviso(e.message, "erro"); }
});
$("#bt-nomes").addEventListener("click", () => { nomes = !nomes; aba(abaAtual); });
$("#bt-nomes2").addEventListener("click", () => { nomes = !nomes; aba(abaAtual); });
document.addEventListener("keydown", ev => {
  if (ev.key === "F1") { ev.preventDefault(); aba("ajuda"); }
  else if (ev.ctrlKey && ev.key.toLowerCase() === "e") { ev.preventDefault(); aba("config"); }
  else if (ev.ctrlKey && ev.key.toLowerCase() === "d") { ev.preventDefault(); aba("dia_hora"); }
  else if (ev.ctrlKey && ev.key.toLowerCase() === "n") { ev.preventDefault(); aba("pessoas"); }
  else if (!ev.ctrlKey && ev.key.toLowerCase() === "n" && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) { nomes = !nomes; aba(abaAtual); }
});
// V5 (21/11): modo instrução com 7 balões numerados (desenho, tela 14). Liga/desliga na Ajuda; fica ligado entre as telas.
const BALOES = [
  ["#lateral", "Barra de ferramentas: Perguntar (Ctrl+D), Roda, Matriz, Leitura, Céu de hoje, Nomes (N), PDF (Ctrl+E) e Ajuda (F1)."],
  ["#abas", "Abas: cada tela do programa. Comece por Pessoas, depois Mapa; Dia alvo e Dia e hora respondem sobre datas."],
  ["#quem", "Pessoa ativa: todo cálculo usa esta pessoa. Troque em Pessoas."],
  ["#conteudo svg", "Roda do mapa: planetas, signos e casas. Passe o mouse ou ligue Nomes (N) para ler os glifos."],
  ["#conteudo .tag, #conteudo .chip, #conteudo table", "Etiquetas de camada: dizem de onde veio cada frase (trânsito, Lua, hora planetária, numerologia...)."],
  ["#abas button[data-aba=retorno]", "Retorno: depois do compromisso, diga frase por frase se aconteceu. Uma frase é de controle e só é revelada no fim."],
  ["#status", "Faixa de situação: cálculo usado, tzdata, cidades locais e avisos. Se algo der errado (arquivo estragado), aparece aqui em amarelo."],
];
function baloes(liga) {
  if (liga !== undefined) localStorage.setItem("astral_baloes", liga ? "1" : "0");
  document.querySelectorAll(".balao").forEach(x => x.remove());
  if (localStorage.getItem("astral_baloes") !== "1") return;
  const sobra = [];
  BALOES.forEach(([sel, txt], i) => {
    const alvo = document.querySelector(sel), b = document.createElement("div");
    b.className = "balao"; b.innerHTML = `<b>${i + 1}</b><span>${txt}</span>`;
    if (alvo && alvo.getBoundingClientRect().width) {
      const r = alvo.getBoundingClientRect();
      b.style.left = Math.min(window.innerWidth - 40, r.left + window.scrollX + 6) + "px"; b.style.top = (r.top + window.scrollY + 4) + "px";
      document.body.appendChild(b);
    } else sobra.push(b);
  });
  if (sobra.length) {      // balão cujo alvo não está nesta tela vai para o canto, para nenhum sumir
    const c = document.createElement("div"); c.className = "balao canto"; c.innerHTML = "<small>Nesta tela não aparecem:</small>";
    sobra.forEach(b => { b.className = "balao solto"; c.appendChild(b); }); document.body.appendChild(c);
  }
}
window.addEventListener("resize", () => baloes());
// V3 (20/11): link direto para uma tela (ex.: #dia_alvo), usado também na conferência das telas
const inicial = (location.hash || "").slice(1);
definirModo(modo); montarAbas(); aba(ABAS.some(([k]) => k === inicial) || ["entrada", "resultado"].includes(inicial) ? inicial : "entrada");

// versão pública (GitHub/celular): esconde o que é só do PC e põe o rodapé de dados e o painel "Computador"
const PC_ZIP = "site/publico/ASTRAL_para_PC.zip?v=5.5";
function painelComputador() {
  let p = document.querySelector("#painel-pc");
  if (!p) { p = document.createElement("div"); p.id = "painel-pc"; document.body.appendChild(p); p.addEventListener("click", e => { if (e.target === p) p.classList.remove("on"); }); }
  let guardado = ""; try { guardado = localStorage.getItem("astral_pc") || ""; } catch (e) { /* sem armazenamento */ }
  p.innerHTML = `<div class="caixa-pc"><h2>💻 Usar no meu computador</h2>
    <h3>1. Baixar o programa para o computador</h3>
    <p>É o mesmo ASTRAL em uma janela própria, com dados guardados no seu computador. Na primeira instalação, as dependências podem ser baixadas da internet.</p>
    <ol><li>Baixe o arquivo abaixo e extraia (botão direito → Extrair tudo).</li><li>No Windows 10/11 de 64 bits, o instalador gráfico verifica e prepara as dependências automaticamente.</li><li>No Windows, abra <b>ASTRAL.exe</b>, <b>ABRIR_ASTRAL.exe</b> ou <b>INSTALAR_ASTRAL.exe</b>. No macOS, abra <b>INSTALAR_ASTRAL.app</b>; no Linux, abra <b>INSTALAR_ASTRAL_LINUX</b>. macOS/Linux precisam de Python 3.11+ com Tk.</li></ol>
    <div class="linha-bt"><a class="bt" href="${PC_ZIP}" download="ASTRAL_para_PC.zip">⬇ Baixar o programa (.zip)</a></div>
    <h3>2. Ligar este celular ao meu computador</h3>
    <p>No Windows, abra <b>ABRIR_ASTRAL_CELULAR.exe</b>; no Linux/macOS, execute <b>python3 ASTRAL_PC.py --celular</b>. Ele mostra um <b>QR</b>, o endereço e um <b>PIN novo</b> a cada abertura. Aponte a câmera do celular para o QR (ou digite o endereço aqui). O celular precisa estar no mesmo Wi-Fi. Aí tudo o que você fizer no celular fica salvo no programa do seu computador.</p>
    <input id="pc-end" placeholder="endereço que o computador mostra, ex.: 192.168.0.15:48873" value="" inputmode="url" autocomplete="off">
    <div class="linha-bt"><button class="bt" id="pc-abrir">Abrir meu computador</button><button class="mini" id="pc-fechar">Fechar</button></div>
    <p class="aviso" style="font-size:12px">O endereço é da sua rede de casa (http). O PIN é digitado na tela do computador que abrir; ele muda toda vez que o programa abre no PC.</p></div>`;
  p.querySelector("#pc-end").value = guardado;
  p.classList.add("on");
  p.querySelector("#pc-fechar").onclick = () => p.classList.remove("on");
  p.querySelector("#pc-abrir").onclick = () => {
    let v = p.querySelector("#pc-end").value.trim().replace(/^https?:\/\//i, "").replace(/\/.*$/, "");
    if (!/^[\w.\-]+(:\d{2,5})?$/.test(v)) { aviso("Digite só o endereço, como 192.168.0.15:48873.", "erro"); return; }
    try { localStorage.setItem("astral_pc", v); } catch (e) { /* sem armazenamento */ }
    location.href = "http://" + v + "/";
  };
}
if (window.ASTRAL_PUBLICO) {
  document.body.classList.add("publico");
  document.addEventListener("DOMContentLoaded", () => {
    const st = document.querySelector("#status");
    if (st && !document.querySelector("#rodape-publico")) {
      const r = document.createElement("div"); r.id = "rodape-publico";
      r.innerHTML = '<a href="#" id="pb-apagar">Apagar meus dados deste navegador</a> · <a href="#" id="pb-pc">Usar no meu computador</a>';
      document.body.appendChild(r);
      r.querySelector("#pb-apagar").onclick = e => { e.preventDefault(); window.astralApagarTudo(); };
      r.querySelector("#pb-pc").onclick = e => { e.preventDefault(); painelComputador(); };
    }
  });
}
document.addEventListener("click", e => { if (e.target.closest && e.target.closest("#bt-pc")) painelComputador(); });
