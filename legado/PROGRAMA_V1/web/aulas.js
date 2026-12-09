// ASTRAL · aulas e exercícios (22/11/2026). Só liga os botões das telas Aulas e Exercícios; as contas e as respostas vêm do programa (servidor local).
"use strict";
(() => {
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  let timer = null;

  // ---- passos e teste das aulas
  document.addEventListener("click", async ev => {
    const b = ev.target.closest("button[data-aula], button[data-ex]");
    if (!b) return;
    try {
      if (b.dataset.aula === "passo") {
        await acao("aula_passo", { licao: b.dataset.licao, passo: +b.dataset.passo, feito: true });
        b.textContent = "✓ entendi"; return;
      }
      if (b.dataset.aula === "foco-ini") return iniciarFoco(b);
      if (b.dataset.aula === "foco-gravar") {
        const j = await acao("aula_foco", { dados: { tecnica: b.dataset.tec, antes: +b.dataset.antes, depois: +document.getElementById("foco-depois-" + b.dataset.tec).value } });
        aviso("Registro gravado. Mudança média desta técnica: " + (j.por_tecnica.find(x => x.n && x.tecnica)?.media ?? "—"), "ok"); return aba("aulas", { licao: "C1" });
      }
      if (b.dataset.ex === "op") {
        const q = document.getElementById("ex-q");
        document.querySelectorAll("#ex-q [data-ex=op]").forEach(x => x.disabled = true);
        const ms = Date.now() - (window.__exT0 || Date.now());
        const r = await acao("ex_responder", { token: JSON.parse(q.dataset.token), escolha: +b.dataset.i, ms });
        document.querySelectorAll("#ex-q [data-ex=op]").forEach(x => { if (+x.dataset.i === r.correta) x.classList.add("certa"); else if (x.dataset.i === b.dataset.i) x.classList.add("errada"); });
        document.getElementById("ex-res").innerHTML = `<p class="${r.acertou ? "ok-txt" : "erro-txt"}"><b>${r.acertou ? "Acertou" : "Errou"}</b> (${(ms / 1000).toFixed(1)} s)${r.gravado ? " · caixa " + r.caixa : ""}.</p><p>${esc(r.explicacao)}</p>
          <button class="bt" data-ex="prox">Próxima</button>`;
        return;
      }
      if (b.dataset.ex === "prox") { const q = document.getElementById("ex-q"); return aba("exercicios", { tipo: q.dataset.tipo || "" }); }
    } catch (e) { aviso(e.message, "erro"); }
  });

  document.addEventListener("submit", async ev => {
    const f = ev.target.closest("form[data-aula=quiz]");
    if (!f) return;
    ev.preventDefault(); ev.stopPropagation();
    try {
      const n = f.querySelectorAll(".opcoes").length, r = [];
      for (let i = 0; i < n; i++) { const x = f.querySelector(`input[name=q${i}]:checked`); if (!x) { aviso("Responda todas as perguntas.", "erro"); return; } r.push(+x.value); }
      const j = await acao("aula_quiz", { licao: f.dataset.licao, respostas: r });
      f.parentElement.querySelector(".resultado-quiz").innerHTML = `<p><b>${j.acertos} de ${j.total}</b> (melhor: ${j.melhor}/${j.total})</p>` + j.detalhe.map((d, i) =>
        `<p class="${d.ok ? "ok-txt" : "erro-txt"}">${i + 1}. ${d.ok ? "certo" : "errado"} · resposta: ${esc(d.certa)}<br><span class="aviso">${esc(d.explicacao)}</span></p>`).join("");
    } catch (e) { aviso(e.message, "erro"); }
  }, true);

  // ---- Concentração: respiração 4-2-6 guiada (devagar, sem piscar) e contagem para as outras técnicas
  function iniciarFoco(b) {
    const tec = b.dataset.tec, min = +b.dataset.min, palco = document.getElementById("palco-" + tec);
    const antes = +document.getElementById("foco-antes-" + tec).value;
    clearInterval(timer);
    let resta = min * 60;
    palco.innerHTML = `<div class="foco-ar" id="ar-${tec}" style="width:90px;height:90px;border-radius:50%;margin:12px auto;background:rgba(202,138,4,.28);border:1px solid rgba(234,179,8,.5);transition:transform 4s ease-in-out"></div>
      <p class="aviso" id="fase-${tec}" style="text-align:center"></p><p id="rel-${tec}" style="text-align:center;font-size:1.2em"></p><div class="linha"><button class="mini" id="parar-${tec}">Parar</button></div>`;
    const ar = document.getElementById("ar-" + tec), fase = document.getElementById("fase-" + tec), rel = document.getElementById("rel-" + tec);
    const ciclo = [["Inspire", 4, 1.5], ["Segure", 2, 1.5], ["Solte devagar", 6, 1]];
    let c = 0, t = 0;
    const passo = () => {
      resta--; rel.textContent = `${Math.floor(resta / 60)}:${String(resta % 60).padStart(2, "0")}`;
      if (tec === "resp") {
        if (t === 0) { const [nome, dur, esc2] = ciclo[c]; fase.textContent = nome + "…"; ar.style.transitionDuration = dur + "s"; ar.style.transform = `scale(${esc2})`; }
        t++; if (t >= ciclo[c][1]) { t = 0; c = (c + 1) % 3; }
      } else if (resta === min * 60 - 1) {
        fase.textContent = ({ olhar: "Olhe só a roda. Ache o ascendente, o Sol e a Lua. Se a mente fugir, volte ao ponto onde parou.", pomodoro: "Uma aula só. Sem trocar de aba.", ensinar: "Explique o cálculo em voz alta, sem olhar a tela." })[tec] || "";
        ar.style.display = "none";
      }
      if (resta <= 0) fim();
    };
    const fim = () => {
      clearInterval(timer);
      palco.innerHTML = `<p>Terminou. Como está a concentração agora? (0 a 5)</p><div class="linha"><select id="foco-depois-${tec}">${[0, 1, 2, 3, 4, 5].map(i => `<option>${i}</option>`).join("")}</select>
        <button class="bt" data-aula="foco-gravar" data-tec="${tec}" data-antes="${antes}">Gravar o registro</button></div>`;
    };
    document.getElementById("parar-" + tec).onclick = () => { clearInterval(timer); palco.innerHTML = '<p class="aviso">Parado. Nada foi gravado.</p>'; };
    rel.textContent = `${min}:00`; timer = setInterval(passo, 1000);
  }

  // marca o início de cada pergunta nova (para medir o tempo)
  new MutationObserver(() => { if (document.getElementById("ex-q")) window.__exT0 = Date.now(); }).observe(document.getElementById("conteudo"), { childList: true });
})();
