// ASTRAL V2 · sons curtos gerados na hora pelo Web Audio (Claude, 02/12/2026). Nenhum arquivo de áudio.
// batida(n): "tum" grave (n muda o timbre do brilho por cima); acorde(): fecho suave; clique(): toque leve de botão.
'use strict';
(() => {
  let ctx = null, mudo = false;
  try { mudo = localStorage.getItem('astral:mudo') === '1'; } catch (e) { }
  const ac = () => { if (!ctx) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return null; ctx = new C(); } if (ctx.state === 'suspended') ctx.resume(); return ctx; };
  function tom(freq, dur, tipo = 'sine', vol = .2, atraso = 0, desce = 0) {
    const c = ac(); if (!c || mudo) return;
    const t = c.currentTime + atraso, o = c.createOscillator(), g = c.createGain();
    o.type = tipo; o.frequency.setValueAtTime(freq, t); if (desce) o.frequency.exponentialRampToValueAtTime(Math.max(20, freq * desce), t + dur);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(c.destination); o.start(t); o.stop(t + dur + 0.05);
  }
  const ESCALA = [261.6, 329.6, 392, 523.3, 659.3];
  window.Som = {
    batida(n = 0) { tom(110, .32, 'sine', .55, 0, .35); tom(ESCALA[n % ESCALA.length] * 2, .5, 'triangle', .05, .01); },
    acorde() { [261.6, 329.6, 392, 523.3].forEach((f, i) => tom(f, 1.6, 'sine', .06, i * .07)); },
    clique() { tom(880, .08, 'triangle', .04); },
    sino() { tom(1046, .9, 'sine', .05); tom(1568, .7, 'sine', .03, .05); },
    get mudo() { return mudo; },
    alternar() { mudo = !mudo; try { localStorage.setItem('astral:mudo', mudo ? '1' : '0'); } catch (e) { } return mudo; },
  };
})();
