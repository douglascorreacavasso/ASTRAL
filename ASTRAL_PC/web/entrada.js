// ASTRAL · assistente da primeira tela (01/12/2026): modo simples ou profissional, um campo por vez, bem grande.
// Só cuida da tela: ao Calcular entrega tudo ao mesmo salvar_pessoa de sempre (nenhum cálculo novo aqui).
"use strict";
(() => {
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const REQ = [
    { k: "nome", q: "Escreva seu nome completo", tipo: "text", ph: "Nome e sobrenomes", ok: v => v.trim().length >= 2 || "Escreva o nome." },
    { k: "data", q: "Escreva sua data de nascimento", tipo: "date", ok: v => (/^\d{4}-\d\d-\d\d$/.test(v) && +v.slice(0, 4) >= 1800 && +v.slice(0, 4) <= 2100) || "Escolha uma data válida (dia, mês e ano)." },
    { k: "hora", q: "Escreva a hora em que você nasceu", tipo: "time", ok: (v, e) => e.nao_sei || /^\d\d:\d\d$/.test(v) || "Escreva a hora (ex.: 14:30) ou marque que não sabe." },
    { k: "cidade", q: "Escreva a cidade onde você nasceu", tipo: "text", ph: "Digite e escolha na lista", ok: v => v.trim().length >= 2 || "Escreva a cidade." },
  ];
  const ROT = { nome: "Nome", data: "Nascimento", hora: "Hora", cidade: "Cidade", apelido: "Chamar de", confianca: "Hora", coords: "Coordenadas", sexo: "Sexo", sangue: "Sangue", relacao: "Relação" };
  const PARC = { nome: "Escreva o nome completo da outra pessoa", data: "Escreva a data de nascimento dela", hora: "Escreva a hora em que ela nasceu", cidade: "Escreva a cidade onde ela nasceu" };
  const E = { modo: "", i: 0, edit: null, v: {}, erro: "", parceiro: false };
  const raiz = () => document.getElementById("entrada-fluxo");

  function fmtData(d) { return d ? d.split("-").reverse().join("/") : ""; }
  function respostas() {
    const v = E.v, r = [];
    REQ.forEach(c => { if (done(c.k)) r.push([c.k, c.k === "data" ? fmtData(v.data) : c.k === "hora" ? (v.nao_sei ? "sem hora" : v.hora) : v[c.k], false]); });
    if (E.modo === "profissional") {
      if (v.apelido) r.push(["apelido", v.apelido, true]);
      if (v.confianca) r.push(["confianca", ({ exata: "exata", "15": "±15 min", "60": "±1 h" })[v.confianca] || v.confianca, true]);
      if (v.lat && v.lon) r.push(["coords", `${v.lat}, ${v.lon}`, true]);
      if (v.sexo) r.push(["sexo", v.sexo === "F" ? "feminino" : "masculino", true]);
      if (v.sangue) r.push(["sangue", v.sangue, true]);
      if (v.relacao) r.push(["relacao", ({ propria: "própria", terceira: "outra pessoa", coisa: "coisa ou evento" })[v.relacao], true]);
    }
    return r;
  }
  function done(k) { return k === "hora" ? (E.v.nao_sei || !!E.v.hora) : !!E.v[k]; }

  function chips() {
    return `<div class="ent-chips">${respostas().map(([k, t, opc]) => `<button class="ent-chip" data-entrada="chip" data-k="${k}" data-opc="${opc ? 1 : 0}" title="clique para mudar">${esc(ROT[k])}: ${esc(t)}</button>`).join("")}</div>`;
  }

  function passo(c) {
    const v = E.v[c.k] || "", nao = c.k === "hora" && E.v.nao_sei;
    const pos = E.edit ? "" : `<div class="ent-prog">${E.i + 1} de ${REQ.length}</div>`;
    raiz().innerHTML = pos + chips() + `<div class="ent-pergunta">${esc(E.parceiro ? PARC[c.k] : c.q)}</div>
      <input class="ent-campo" id="ent-campo" type="${c.tipo}" value="${esc(v)}" ${c.ph ? `placeholder="${esc(c.ph)}"` : ""} ${c.k === "cidade" ? 'list="cidades" autocomplete="off"' : ""} ${nao ? "disabled" : ""} aria-label="${esc(E.parceiro ? PARC[c.k] : c.q)}">
      ${c.k === "hora" ? `<label class="ent-check"><input type="checkbox" id="ent-nao" ${nao ? "checked" : ""}> Não sei a hora (o mapa sai sem ascendente e sem casas)</label>` : ""}
      <div class="ent-erro" id="ent-erro">${esc(E.erro)}</div>
      <div class="ent-linha">${!E.edit && E.i > 0 ? '<button class="mini" data-entrada="voltar">Voltar</button>' : ""}<button class="bt" data-entrada="seguir">${E.edit ? "Guardar" : "Continuar"}</button></div>`;
    const campo = document.getElementById("ent-campo");
    campo.focus();
    campo.addEventListener("keydown", ev => { if (ev.key === "Enter") { ev.preventDefault(); seguir(); } });
    const nao_ = document.getElementById("ent-nao");
    if (nao_) nao_.onchange = () => { E.v.nao_sei = nao_.checked; if (nao_.checked) E.v.hora = ""; campo.disabled = nao_.checked; if (!nao_.checked) campo.focus(); };
  }

  function seguir() {
    const c = E.edit ? REQ.find(x => x.k === E.edit) : REQ[E.i];
    const campo = document.getElementById("ent-campo");
    if (c.k !== "hora" || !E.v.nao_sei) E.v[c.k] = campo.value.trim();
    const r = c.ok(E.v[c.k] || "", E.v);
    if (r !== true) { E.erro = r; E.v[c.k] = c.k === "hora" ? E.v[c.k] : ""; return passo(c); }
    E.erro = "";
    if (E.edit) E.edit = null; else E.i++;
    desenhar();
  }

  // campos opcionais do profissional: o preenchido vira etiqueta lá em cima e some desta lista
  function opcionais() {
    const v = E.v, c = [];
    const cx = (t, corpo, dica) => c.push(`<div class="caixa"><h2 style="font-size:18px">${esc(t)}</h2>${corpo}${dica ? `<small>${esc(dica)}</small>` : ""}</div>`);
    if (!v.apelido) cx("Como quer ser chamado(a)", '<input data-opc="apelido" maxlength="40" placeholder="apelido (opcional)">', "Aparece nos títulos; o nome completo fica só para a numerologia.");
    if (!v.confianca && !v.nao_sei) cx("Confiança na hora", '<select data-opc="confianca"><option value="">escolher…</option><option value="exata">exata</option><option value="15">±15 minutos</option><option value="60">±1 hora</option></select>');
    if (!(v.lat && v.lon)) cx("Coordenadas", '<div style="display:flex;gap:8px"><input data-opc="lat" placeholder="latitude (ex.: -22.9)"><input data-opc="lon" placeholder="longitude (ex.: -47.06)"></div>', "Só se a cidade não estiver na lista. Sul e oeste são negativos.");
    if (!v.sexo) cx("Sexo (só para o Feng Shui)", '<select data-opc="sexo"><option value="">escolher…</option><option value="F">feminino</option><option value="M">masculino</option></select>');
    if (!v.sangue) cx("Tipo sanguíneo", '<input data-opc="sangue" maxlength="4" placeholder="ex.: O+">');
    if (!v.relacao) cx("Esta pessoa é", '<select data-opc="relacao"><option value="">escolher…</option><option value="propria">eu mesmo(a)</option><option value="terceira">outra pessoa</option><option value="coisa">coisa ou evento</option></select>');
    if (v.relacao === "terceira" && !v.consentiu) cx("Consentimento", '<label class="ent-check" style="justify-content:flex-start"><input type="checkbox" data-opc="consentiu"> Esta pessoa sabe e concordou</label>', "Obrigatório para o mapa de outra pessoa.");
    return c.length ? `<div class="ent-opc">${c.join("")}</div>` : "";
  }

  function final() {
    const pro = E.modo === "profissional" && !E.parceiro, bloqueado = (E.parceiro && !E.v.consentiu) || (E.v.relacao === "terceira" && !E.v.consentiu);
    raiz().innerHTML = chips() + `<div class="ent-pergunta">${E.parceiro ? "Pronto! Vamos calcular o mapa dos dois." : pro ? "Tudo certo. Calcule agora ou acrescente mais dados." : "Pronto! Vamos calcular o seu mapa."}</div>
      ${E.parceiro ? `<label class="ent-check"><input type="checkbox" id="ent-ok" ${E.v.consentiu ? "checked" : ""}> Esta pessoa sabe e concordou</label>` : ""}
      <div class="ent-erro" id="ent-erro">${esc(E.erro)}</div>
      <div class="ent-linha"><button class="bt ent-calcular" data-entrada="calcular" ${bloqueado ? "disabled" : ""}>Calcular</button></div>
      ${bloqueado ? '<p class="aviso" style="text-align:center">Para o mapa de outra pessoa, marque que ela sabe e concordou.</p>' : ""}
      ${pro ? `<p class="aviso" style="text-align:center">Campos opcionais: o que você preenche vira etiqueta lá em cima e sai desta lista.</p>${opcionais()}` : ""}`;
    const ok = document.getElementById("ent-ok");
    if (ok) ok.onchange = () => { E.v.consentiu = ok.checked; final(); };
    raiz().querySelector(".ent-calcular").focus();
    raiz().querySelectorAll("[data-opc]").forEach(el => el.addEventListener("change", () => {
      const k = el.dataset.opc;
      if (el.type === "checkbox") E.v[k] = el.checked;
      else E.v[k] = el.value.trim();
      if (k === "lat" || k === "lon") { if (!(E.v.lat && E.v.lon)) return; }
      desenhar();
    }));
  }

  function desenhar() {
    if (E.edit) return passo(REQ.find(x => x.k === E.edit));
    if (E.i < REQ.length) return passo(REQ[E.i]);
    final();
  }

  async function calcular() {
    const v = E.v, nome = v.nome.trim();
    const dados = { nome: (v.apelido || nome), nome_registro: nome, data: v.data, hora: v.nao_sei ? "" : v.hora, confianca: v.nao_sei ? "nao_sei" : (v.confianca || "exata"),
      cidade: v.cidade, lat: v.lat || "", lon: v.lon || "", sexo: v.sexo || "", sangue: v.sangue || "", relacao: E.parceiro ? "terceira" : (v.relacao || "propria"), consentiu: !!v.consentiu };
    try {
      const j = await acao("salvar_pessoa", { dados });
      aviso("Mapa calculado.", "ok");
      if (E.parceiro) return aba("resultado", { escopo: "casal", outra: j.pessoa });      // a pessoa ativa continua a mesma
      pessoa = j.pessoa;
      return aba("resultado");
    } catch (e) {
      E.erro = e.message; aviso(e.message, "erro");
      if (/cidade|estado|latitude|longitude/i.test(e.message)) E.edit = "cidade"; else if (/data/i.test(e.message)) E.edit = "data"; else if (/hora/i.test(e.message)) E.edit = "hora";
      desenhar();
    }
  }

  window.entradaIniciar = () => {
    E.modo = ""; E.i = 0; E.edit = null; E.v = {}; E.erro = "";
    if (!document.getElementById("entrada")) return;
    const fl = raiz();
    if (modo === "simples" || modo === "profissional") { /* o modo anterior fica marcado, mas a pergunta aparece sempre */ }
    if (document.getElementById("entrada").dataset.parceiro) {
      E.parceiro = true; E.modo = "simples"; document.getElementById("entrada-modo").hidden = true; fl.hidden = false; return desenhar();
    }
    E.parceiro = false;
    fl.hidden = true; document.getElementById("entrada-modo").hidden = false; const fe = document.getElementById("entrada-feitos"); if (fe) fe.hidden = false;
  };

  document.addEventListener("click", ev => {
    const b = ev.target.closest("button[data-entrada]");
    if (!b) return;
    const a = b.dataset.entrada;
    if (a === "modo") {
      definirModo(b.dataset.modo); montarAbas(); E.modo = b.dataset.modo; E.i = 0; E.edit = null; E.v = {}; E.erro = "";
      document.getElementById("entrada-modo").hidden = true; raiz().hidden = false; const fe = document.getElementById("entrada-feitos"); if (fe) fe.hidden = true; return desenhar();
    }
    if (a === "seguir") return seguir();
    if (a === "voltar") { E.erro = ""; E.i = Math.max(0, E.i - 1); return desenhar(); }
    if (a === "chip") {
      const k = b.dataset.k;
      if (b.dataset.opc === "1") { if (k === "coords") { E.v.lat = E.v.lon = ""; } else { E.v[k] = ""; } if (k === "relacao") E.v.consentiu = false; return desenhar(); }
      E.edit = k; E.erro = ""; return desenhar();
    }
    if (a === "calcular") return calcular();
  });
  // o mapa no estilo escolhido cresce até o fim do conteúdo (sem barra de rolagem dentro da página)
  function ajustar(f) { try { const h = f.contentDocument.documentElement.scrollHeight; if (h > 100) f.style.height = (h + 12) + "px"; } catch (e) { /* sem acesso: fica a altura mínima */ } }
  new MutationObserver(() => document.querySelectorAll("iframe.modo-exib").forEach(f => { if (f.dataset.aj) return; f.dataset.aj = "1"; f.addEventListener("load", () => ajustar(f)); ajustar(f); setTimeout(() => ajustar(f), 400); }))
    .observe(document.getElementById("conteudo"), { childList: true });
})();
