/* ASTRAL · tela de abertura (Claude, 07/12/2026, pedido do doug).
   Os 12 signos vêm voando do fundo do céu em espiral, deixam rastro de brilho, passam por uma névoa de luz
   e pousam numa roda em volta do nome. Tudo em canvas, sem arquivo de fora. Brilho suave (sem piscar forte),
   toque ou tecla pula; quem pediu "menos movimento" no sistema vê só a roda parada. */
(function () {
  "use strict";
  const SIGNOS = ["♈", "♉", "♊", "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓"].map(s => s + "︎");
  const NOMES = ["Áries", "Touro", "Gêmeos", "Câncer", "Leão", "Virgem", "Libra", "Escorpião", "Sagitário", "Capricórnio", "Aquário", "Peixes"];
  const DUR = 6.6, SAIDA = 0.9;            // segundos até começar a sumir e tempo do sumiço
  const calmo = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  function montar() {
    if (document.getElementById("abertura")) return;
    const el = document.createElement("div");
    el.id = "abertura";
    el.setAttribute("role", "presentation");
    el.innerHTML = '<canvas></canvas><div class="ab-titulo"><b>ASTRAL</b><span>o céu do seu nascimento</span></div>' +
      '<button class="ab-pular" type="button" title="pular a abertura">pular ›</button>';
    document.body.appendChild(el);
    const cv = el.querySelector("canvas"), g = cv.getContext("2d");
    let W = 0, H = 0, dpr = 1;
    function medir() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      W = el.clientWidth; H = el.clientHeight;
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    medir(); window.addEventListener("resize", medir);

    // céu: estrelas fixas com cintilar lento e fraco
    const rnd = (a, b) => a + Math.random() * (b - a);
    const estrelas = Array.from({ length: 240 }, () => ({ x: Math.random(), y: Math.random(), r: rnd(0.3, 1.4), f: rnd(0.3, 1.1), p: rnd(0, 6.3), a: rnd(0.25, 0.8) }));
    // névoa: manchas grandes de luz que andam devagar
    const nevoa = [[268, 0.16], [232, 0.12], [40, 0.07], [290, 0.13], [210, 0.1], [320, 0.08]].map(([h, a], i) => ({
      h, a, x: rnd(0.15, 0.85), y: rnd(0.2, 0.8), r: rnd(0.35, 0.6), vx: rnd(-0.012, 0.012), vy: rnd(-0.008, 0.008), p: i }));
    const fagulhas = [];
    const t0 = performance.now();
    let fim = false, saindo = -1, raf = 0;

    const eas = x => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);
    function posicao(i, t, R) {
      // cada signo entra de fora da tela numa espiral larga, passa "perto" (fica maior) e pousa na roda;
      // o caminho fica sempre fora do círculo do nome, então o rastro nunca passa por cima do título
      const cx = W / 2, cy = H * 0.47;
      const atraso = i * 0.15, u = Math.max(0, Math.min(1, (t - atraso) / 3.0));
      const ar = i * Math.PI / 6 - Math.PI / 2 + t * 0.06;           // lugar final na roda (girando devagar)
      const v = eas(u);
      const Rini = Math.hypot(W, H) * 0.62;
      const r = R + (Rini - R) * Math.pow(1 - v, 1.35);
      const a = ar + (1 - v) * Math.PI * 1.25;
      const rs = Math.max(18, R * 0.16);
      const perto = Math.sin(Math.min(1, u * 1.15) * Math.PI);       // no meio do voo passa mais perto de quem olha
      return { x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r * (0.8 + 0.2 * v), s: rs * (0.7 + 0.9 * perto * (1 - v * 0.5)),
               al: calmo ? 1 : Math.min(1, u * 4), k: calmo ? 1 : (u >= 1 ? 1 : v * 0.97), u };
    }

    function quadro(agora) {
      const t = calmo ? 3 : (agora - t0) / 1000;
      const R = Math.min(W, H) * 0.33;
      g.globalCompositeOperation = "source-over";
      const fundo = g.createRadialGradient(W / 2, H * 0.47, 0, W / 2, H * 0.47, Math.max(W, H) * 0.75);
      fundo.addColorStop(0, "#1d1748"); fundo.addColorStop(0.55, "#110d2e"); fundo.addColorStop(1, "#06051a");
      g.fillStyle = fundo; g.fillRect(0, 0, W, H);

      // névoa de luz
      g.globalCompositeOperation = "lighter";
      for (const n of nevoa) {
        const x = (n.x + n.vx * t) * W, y = (n.y + n.vy * t) * H, r = n.r * Math.max(W, H);
        const gr = g.createRadialGradient(x, y, 0, x, y, r);
        const a = n.a * (0.75 + 0.25 * Math.sin(t * 0.4 + n.p));
        gr.addColorStop(0, `hsla(${n.h},70%,62%,${a})`); gr.addColorStop(1, `hsla(${n.h},70%,40%,0)`);
        g.fillStyle = gr; g.fillRect(0, 0, W, H);
      }
      // estrelas
      for (const e of estrelas) {
        const a = e.a * (0.7 + 0.3 * Math.sin(t * e.f + e.p));
        g.fillStyle = `rgba(235,228,255,${a})`;
        g.beginPath(); g.arc(e.x * W, e.y * H, e.r, 0, 6.283); g.fill();
      }
      // roda que aparece quando os signos pousam
      const ps = SIGNOS.map((_, i) => posicao(i, t, R));
      const kRoda = Math.min(...ps.map(p => p.k));
      if (kRoda > 0) {
        g.globalCompositeOperation = "source-over";
        g.strokeStyle = `rgba(232,201,135,${0.32 * kRoda})`; g.lineWidth = 1;
        for (const rr of [R * 1.2, R * 0.8]) { g.beginPath(); g.arc(W / 2, H * 0.47, rr, 0, 6.283); g.stroke(); }
        for (let i = 0; i < 12; i++) {
          const a = i * Math.PI / 6 - Math.PI / 2 + Math.PI / 12 + t * 0.06;
          g.beginPath();
          g.moveTo(W / 2 + Math.cos(a) * R * 0.8, H * 0.47 + Math.sin(a) * R * 0.8);
          g.lineTo(W / 2 + Math.cos(a) * R * 1.2, H * 0.47 + Math.sin(a) * R * 1.2); g.stroke();
        }
      }
      // fagulhas (rastro de brilho)
      g.globalCompositeOperation = "lighter";
      if (!calmo) ps.forEach(p => {
        if (p.al > 0.05 && p.k < 0.98) for (let j = 0; j < 2; j++)
          fagulhas.push({ x: p.x + rnd(-4, 4), y: p.y + rnd(-4, 4), vx: rnd(-14, 14), vy: rnd(-14, 14), v: 0, m: rnd(0.45, 1.0), r: rnd(0.8, 2.0), h: Math.random() < 0.6 ? 45 : 265 });
      });
      const dt = 1 / 60;
      for (let i = fagulhas.length - 1; i >= 0; i--) {
        const f = fagulhas[i]; f.v += dt;
        if (f.v > f.m) { fagulhas.splice(i, 1); continue; }
        f.x += f.vx * dt; f.y += f.vy * dt;
        const a = (1 - f.v / f.m) * 0.75;
        const gr = g.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.r * 4);
        gr.addColorStop(0, `hsla(${f.h},90%,82%,${a})`); gr.addColorStop(1, `hsla(${f.h},90%,60%,0)`);
        g.fillStyle = gr; g.fillRect(f.x - f.r * 4, f.y - f.r * 4, f.r * 8, f.r * 8);
      }
      if (fagulhas.length > 900) fagulhas.splice(0, fagulhas.length - 900);
      // signos com halo
      g.textAlign = "center"; g.textBaseline = "middle";
      ps.forEach((p, i) => {
        if (p.al <= 0) return;
        const halo = g.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.s * 1.3);
        halo.addColorStop(0, `rgba(240,214,150,${0.28 * p.al})`); halo.addColorStop(1, "rgba(240,214,150,0)");
        g.globalCompositeOperation = "lighter"; g.fillStyle = halo;
        g.fillRect(p.x - p.s * 1.3, p.y - p.s * 1.3, p.s * 2.6, p.s * 2.6);
        g.globalCompositeOperation = "source-over";
        g.font = `${Math.round(p.s)}px "Segoe UI Symbol","Noto Sans Symbols","DejaVu Sans",serif`;
        g.fillStyle = `rgba(244,226,180,${p.al})`;
        g.fillText(SIGNOS[i], p.x, p.y);
        if (p.k > 0.9 && W > 520) {
          g.font = `${Math.max(10, Math.round(p.s * 0.32))}px Georgia,serif`;
          g.fillStyle = `rgba(214,206,240,${0.7 * (p.k - 0.9) * 10})`;
          g.fillText(NOMES[i], p.x, p.y + p.s * 0.85);
        }
      });
      if (!calmo && t > 1.7) el.classList.add("ab-nome");
      if (calmo) el.classList.add("ab-nome");
      if (saindo < 0 && t > (calmo ? 1.6 : DUR)) sair();
      if (!fim) raf = requestAnimationFrame(quadro);
    }
    function sair() {
      if (saindo >= 0) return;
      saindo = performance.now();
      el.classList.add("ab-saindo");
      setTimeout(() => { fim = true; cancelAnimationFrame(raf); window.removeEventListener("resize", medir); el.remove(); }, SAIDA * 1000);
    }
    el.addEventListener("click", sair);
    window.addEventListener("keydown", function k() { sair(); window.removeEventListener("keydown", k); });
    raf = requestAnimationFrame(quadro);
    window.astralAbertura = { sair };
  }
  // Mostra ao abrir o programa. ?sem_abertura=1 desliga (usado nos testes automáticos).
  if (/[?&]sem_abertura=1/.test(location.search)) return;
  if (document.body) montar(); else document.addEventListener("DOMContentLoaded", montar);
})();
