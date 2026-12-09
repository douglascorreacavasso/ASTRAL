// ASTRAL V2 · fundo do universo em movimento constante (Claude, 02/12/2026; refeito pelo pedido do doug de 02/12 14:07).
// Referência de qualidade: o céu do Jogo das Esferas (estrelas coloridas que cintilam, as maiores com raios em cruz).
// Camadas: gradiente do espaço → nebulosas que respiram e derivam → poeira cósmica → 3 camadas de estrelas com paralaxe
// (mouse/inclinação) e cintilação → estrelas cadentes → constelações que se ligam devagar → anel do zodíaco e geometria
// esotérica girando atrás (o "círculo de fundo" que o doug gostou continua). Pausa quando a janela some; 30 quadros/s;
// modo leve no celular; sem movimento se o sistema pedir "reduzir movimento".
'use strict';
(() => {
  const rnd = (a, b) => a + Math.random() * (b - a);
  const CORES = ['#ffffff', '#ffffff', '#ffffff', '#ffd9f4', '#bcd4ff', '#bcd4ff', '#ffe9b8', '#d9ccff'];
  function iniciar(cv, opt = {}) {
    const g = cv.getContext('2d');
    const leve = opt.leve ?? (matchMedia('(max-width: 760px)').matches || (navigator.hardwareConcurrency || 8) <= 4);
    const parado = matchMedia('(prefers-reduced-motion: reduce)').matches;
    let W = 0, H = 0, D = 1, est = [], poeira = [], cadentes = [], neb = null, constel = [], mx = 0, my = 0, tmx = 0, tmy = 0, ult = 0, vivo = true;
    const intens = { v: opt.intensidade ?? 1 };
    function nebulosa() {
      const c = document.createElement('canvas'), w = Math.ceil(W / 2), h = Math.ceil(H / 2); c.width = w; c.height = h;
      const q = c.getContext('2d'); q.globalCompositeOperation = 'lighter';
      const tons = [[120, 70, 200], [60, 110, 190], [190, 90, 160], [70, 150, 170], [200, 150, 90], [100, 60, 170]];
      for (let i = 0; i < (leve ? 9 : 16); i++) {
        const [r, gg, b] = tons[i % tons.length], x = rnd(-.1, 1.1) * w, y = rnd(-.1, 1.1) * h, R = rnd(.18, .55) * Math.max(w, h);
        const gr = q.createRadialGradient(x, y, 0, x, y, R);
        gr.addColorStop(0, `rgba(${r},${gg},${b},${rnd(.10, .2)})`); gr.addColorStop(.45, `rgba(${r},${gg},${b},${rnd(.04, .08)})`); gr.addColorStop(1, 'rgba(0,0,0,0)');
        q.fillStyle = gr; q.fillRect(0, 0, w, h);
      }
      // filamentos (fios de gás)
      for (let i = 0; i < (leve ? 3 : 6); i++) {
        q.strokeStyle = `rgba(${170 + rnd(0, 60)},${130 + rnd(0, 60)},255,${rnd(.025, .05)})`; q.lineWidth = rnd(20, 60);
        q.beginPath(); let x = rnd(0, w), y = rnd(0, h); q.moveTo(x, y);
        for (let k = 0; k < 4; k++) q.quadraticCurveTo(x + rnd(-w * .4, w * .4), y + rnd(-h * .4, h * .4), x = rnd(0, w), y = rnd(0, h));
        q.filter = 'blur(18px)'; q.stroke(); q.filter = 'none';
      }
      return c;
    }
    function montar() {
      D = Math.min(leve ? 1 : 1.5, devicePixelRatio || 1); W = innerWidth; H = innerHeight;
      cv.width = W * D; cv.height = H * D; cv.style.width = W + 'px'; cv.style.height = H + 'px';
      const area = W * H / (1280 * 800), n = Math.round((leve ? 170 : 420) * Math.min(1.8, Math.max(.5, area)));
      est = [];
      for (let i = 0; i < n; i++) {
        const camada = i % 10 === 0 ? 2 : i % 3 === 0 ? 1 : 0;
        est.push({ x: Math.random(), y: Math.random(), c: camada, r: (camada === 2 ? rnd(1.2, 2.3) : camada === 1 ? rnd(.6, 1.3) : rnd(.25, .8)),
          f: rnd(0, 6.3), v: rnd(.35, 1.8), cor: CORES[(Math.random() * CORES.length) | 0], raio: camada === 2 && Math.random() < .55 });
      }
      poeira = []; for (let i = 0; i < (leve ? 60 : 160); i++) poeira.push({ x: Math.random(), y: Math.random(), r: rnd(.4, 1.4), vx: rnd(-.004, .004), vy: rnd(-.003, .003), a: rnd(.05, .18) });
      // constelações: grupos de 4–6 estrelas médias próximas, ligadas por linhas que acendem e apagam devagar
      constel = []; const medias = est.filter(s => s.c >= 1);
      for (let k = 0; k < (leve ? 2 : 4); k++) {
        const base = medias[(Math.random() * medias.length) | 0]; if (!base) break;
        const viz = medias.filter(s => s !== base && Math.hypot((s.x - base.x) * W, (s.y - base.y) * H) < Math.min(W, H) * .22).slice(0, 5);
        if (viz.length >= 3) constel.push({ pts: [base, ...viz], fase: rnd(0, 6.3) });
      }
      neb = nebulosa();
    }
    function cadente(t) {
      if (cadentes.length < 2 && Math.random() < (leve ? .004 : .008)) {
        const ang = rnd(.15, .55) * Math.PI;
        cadentes.push({ x: rnd(.1, 1) * W, y: rnd(-.05, .45) * H, vx: -Math.cos(ang) * rnd(9, 15), vy: Math.sin(ang) * rnd(6, 11), vida: 0, max: rnd(40, 70) });
      }
    }
    let zod = null; try { zod = window.Glifos ? [...Array(12)].map((_, i) => window.Glifos.path2d(i)) : null; } catch (e) { zod = null; }
    function quadro(t) {
      const s = t / 1000; mx += (tmx - mx) * .04; my += (tmy - my) * .04;
      g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H);
      // nebulosa: deriva lenta + respiração
      if (neb) {
        g.save(); g.globalAlpha = .85 + .15 * Math.sin(s * .21);
        const z = 1.12 + .03 * Math.sin(s * .05);
        g.translate(W / 2 + mx * 8, H / 2 + my * 8); g.rotate(s * .004); g.scale(z, z);
        g.drawImage(neb, -W / 2, -H / 2, W, H); g.restore();
      }
      // geometria esotérica + anel do zodíaco (o círculo de fundo)
      const cx = W * (opt.cx ?? .5) + mx * 14, cy = H * (opt.cy ?? .5) + my * 14, Rb = Math.min(W, H) * (opt.raio ?? .46);
      g.save(); g.translate(cx, cy); g.globalAlpha = .16 * intens.v; g.strokeStyle = '#e8d28a'; g.lineWidth = 1;
      g.save(); g.rotate(s * .012);
      for (const k of [1, .93, .62]) { g.beginPath(); g.arc(0, 0, Rb * k, 0, 6.283); g.stroke(); }
      for (let i = 0; i < 72; i++) { const a = i / 72 * 6.283, r1 = Rb * .93, r2 = Rb * (i % 6 ? .955 : .985); g.beginPath(); g.moveTo(Math.cos(a) * r1, Math.sin(a) * r1); g.lineTo(Math.cos(a) * r2, Math.sin(a) * r2); g.stroke(); }
      if (zod) for (let i = 0; i < 12; i++) {
        const a = (i + .5) / 12 * 6.283, r = Rb * .78; g.save(); g.translate(Math.cos(a) * r, Math.sin(a) * r); g.rotate(a + Math.PI / 2);
        const sc = Rb * .0026; g.scale(sc, sc); g.translate(-12, -12); g.lineWidth = 1.3 / sc; g.lineCap = 'round'; g.stroke(zod[i]); g.restore();
        g.beginPath(); g.moveTo(Math.cos(i / 12 * 6.283) * Rb * .62, Math.sin(i / 12 * 6.283) * Rb * .62); g.lineTo(Math.cos(i / 12 * 6.283) * Rb * .93, Math.sin(i / 12 * 6.283) * Rb * .93); g.stroke();
      }
      g.restore();
      g.save(); g.rotate(-s * .02); g.globalAlpha = .09 * intens.v; g.strokeStyle = '#bcb4ff';
      for (let k = 0; k < 2; k++) { g.beginPath(); for (let i = 0; i <= 3; i++) { const a = i / 3 * 6.283 + k * Math.PI / 3 - Math.PI / 2; const x = Math.cos(a) * Rb * .6, y = Math.sin(a) * Rb * .6; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); }
      for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283; g.beginPath(); g.arc(Math.cos(a) * Rb * .2, Math.sin(a) * Rb * .2, Rb * .2, 0, 6.283); g.stroke(); }
      g.beginPath(); g.arc(0, 0, Rb * .4, 0, 6.283); g.stroke();
      g.restore(); g.restore();
      // poeira cósmica
      g.fillStyle = '#d8d0ff';
      for (const p of poeira) { p.x = (p.x + p.vx / 60 + 1) % 1; p.y = (p.y + p.vy / 60 + 1) % 1; g.globalAlpha = p.a; g.beginPath(); g.arc(p.x * W + mx * 4, p.y * H + my * 4, p.r, 0, 6.283); g.fill(); }
      // constelações
      g.lineWidth = .7;
      for (const c of constel) {
        const a = Math.max(0, Math.sin(s * .12 + c.fase)) * .28; if (a < .01) continue;
        g.globalAlpha = a; g.strokeStyle = '#cfd8ff'; g.beginPath();
        c.pts.forEach((p, i) => { const k = 6 + p.c * 10, x = p.x * W + mx * k, y = p.y * H + my * k; i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke();
      }
      // estrelas
      for (const e of est) {
        const k = 6 + e.c * 10, drift = s * (.0008 + e.c * .0012);
        const x = ((e.x + drift) % 1) * W + mx * k, y = e.y * H + my * k;
        const a = .35 + .65 * Math.abs(Math.sin(s * e.v + e.f));
        g.globalAlpha = a; g.fillStyle = e.cor; g.beginPath(); g.arc(x, y, e.r, 0, 6.283); g.fill();
        if (e.raio) {
          const L = e.r * 6 * a; g.globalAlpha = a * .55;
          const gr = g.createLinearGradient(x - L, y, x + L, y); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(.5, e.cor); gr.addColorStop(1, 'rgba(255,255,255,0)');
          g.fillStyle = gr; g.fillRect(x - L, y - .6, 2 * L, 1.2);
          const gv = g.createLinearGradient(x, y - L, x, y + L); gv.addColorStop(0, 'rgba(255,255,255,0)'); gv.addColorStop(.5, e.cor); gv.addColorStop(1, 'rgba(255,255,255,0)');
          g.fillStyle = gv; g.fillRect(x - .6, y - L, 1.2, 2 * L);
          g.globalAlpha = a * .25; g.fillStyle = e.cor; g.beginPath(); g.arc(x, y, e.r * 3, 0, 6.283); g.fill();
        }
      }
      // estrelas cadentes
      cadente(t);
      cadentes = cadentes.filter(c => {
        c.vida++; c.x += c.vx; c.y += c.vy; const v = 1 - c.vida / c.max; if (v <= 0) return false;
        const gr = g.createLinearGradient(c.x, c.y, c.x - c.vx * 9, c.y - c.vy * 9); gr.addColorStop(0, `rgba(255,246,220,${.9 * v})`); gr.addColorStop(1, 'rgba(255,246,220,0)');
        g.globalAlpha = 1; g.strokeStyle = gr; g.lineWidth = 1.6; g.beginPath(); g.moveTo(c.x, c.y); g.lineTo(c.x - c.vx * 9, c.y - c.vy * 9); g.stroke();
        return true;
      });
      g.globalAlpha = 1;
    }
    function laco(t) {
      if (!vivo) return;
      if (t - ult > (leve ? 45 : 33) && document.visibilityState !== 'hidden') { ult = t; quadro(t); }
      requestAnimationFrame(laco);
    }
    addEventListener('resize', () => { clearTimeout(montar._t); montar._t = setTimeout(() => { montar(); if (parado) quadro(0); }, 150); });
    addEventListener('mousemove', e => { tmx = (e.clientX / W - .5) * 2; tmy = (e.clientY / H - .5) * 2; }, { passive: true });
    addEventListener('deviceorientation', e => { if (e.gamma != null) { tmx = Math.max(-1, Math.min(1, e.gamma / 30)); tmy = Math.max(-1, Math.min(1, (e.beta - 40) / 30)); } }, { passive: true });
    montar();
    if (parado) quadro(0); else requestAnimationFrame(laco);
    return { parar() { vivo = false; }, intensidade(v) { intens.v = v; }, foco(o) { Object.assign(opt, o); } };
  }
  window.Fundo = { iniciar };
})();
