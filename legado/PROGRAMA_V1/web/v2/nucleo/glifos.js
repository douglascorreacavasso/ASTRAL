// ASTRAL V2 · glifos próprios em SVG (Claude, 02/12/2026). Pedido do doug: símbolos detalhados "como os de verdade"
// e traço mais grosso (os da fonte do Windows eram finos e simples). Desenhados à mão numa caixa 24×24, traço arredondado.
// Sem fonte de fora: nada a licenciar. Glifos.svg(id, {tam, cor, traco}) devolve <svg>; Glifos.g(id, x, y, tam, cor) devolve <g> para dentro da roda.
'use strict';
(() => {
  const C = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}"/>`;
  const P = d => `<path d="${d}"/>`;
  const PONTO = (x, y, r = 1.5) => `<circle cx="${x}" cy="${y}" r="${r}" class="ch"/>`;
  const G = {
    // planetas
    sol: C(12, 12, 8.2) + PONTO(12, 12, 1.9),
    lua: P('M15.5 3.2 A9 9 0 1 0 15.5 20.8 A7.2 7.2 0 0 1 15.5 3.2Z'),
    mer: P('M7.6 2.6 A4.6 4.2 0 0 0 16.4 2.6') + C(12, 9.8, 4.3) + P('M12 14.1 V22 M8.4 18.4 H15.6'),
    ven: C(12, 8.4, 5.6) + P('M12 14 V22.4 M8 18.4 H16'),
    mar: C(9.6, 14.4, 5.6) + P('M13.6 10.4 L20.4 3.6 M14.6 3.6 H20.4 V9.4'),
    jup: P('M4.4 8.2 C4.4 4 9.6 2.6 11.2 5.8 C12.6 8.8 9.4 12.8 4.4 16.6 H19.6 M15.4 3.4 V21.6'),
    sat: P('M5.6 5.6 H12.4 M9 2.4 V15 M9 10.6 C9 7.8 16.6 7.6 16.6 12.6 C16.6 15.6 13.4 16.8 13.4 19.4 C13.4 21.2 15 21.8 16.8 20.8'),
    ura: P('M6.6 3 V12 M17.4 3 V12 M6.6 7.6 H17.4 M12 3 V14.4') + C(12, 18, 3.2) + PONTO(12, 18, 1.2),
    net: P('M4.4 4.4 C4.6 11.6 19.4 11.6 19.6 4.4 M12 3.4 V21.6 M7.6 17.4 H16.4 M3 6.2 L4.4 3.4 L5.8 6.2 M18.2 6.2 L19.6 3.4 L21 6.2 M10.6 5.6 L12 3 L13.4 5.6'),
    plu: C(12, 6.4, 3.1) + P('M5.8 4.2 A6.2 6.6 0 0 0 18.2 4.2 M12 11 V22 M8 17.6 H16'),
    nod: P('M7.4 17.2 C3.6 13.6 4.2 4.2 12 4.2 C19.8 4.2 20.4 13.6 16.6 17.2') + C(6.6, 19, 2.4) + C(17.4, 19, 2.4),
    lil: P('M14.6 2.6 A6.4 6.4 0 1 0 14.6 14.4 A5 5 0 0 1 14.6 2.6Z M10.6 14.4 V22 M7.2 18.6 H14'),
    asc: P('M4 20 L10 4 L16 20 M6.4 14 H13.6 M15 4 H21'),
    mc: P('M3 20 V5 L8.2 14 L13.4 5 V20 M21 7.2 C19.8 5 15.6 4.8 15.6 9.6 V15.4 C15.6 20 19.8 20 21 17.8'),
    // signos
    s0: P('M12 21.4 V10.4 M12 10.4 C12 3.4 3 1.8 3.6 8.4 C3.9 10.6 5.6 11.6 6.8 11.2 M12 10.4 C12 3.4 21 1.8 20.4 8.4 C20.1 10.6 18.4 11.6 17.2 11.2'),
    s1: C(12, 15, 5.8) + P('M3.4 3.2 C4.6 9 19.4 9 20.6 3.2'),
    s2: P('M4.4 3.6 C9 5.6 15 5.6 19.6 3.6 M4.4 20.4 C9 18.4 15 18.4 19.6 20.4 M9 5 V19 M15 5 V19'),
    s3: C(7.4, 9, 2.9) + C(16.6, 15, 2.9) + P('M7.4 6.1 C11.6 3.4 17.8 4 20.8 8.2 M16.6 17.9 C12.4 20.6 6.2 20 3.2 15.8'),
    s4: C(7, 15.8, 3.2) + P('M10.2 15.8 C10.2 11 7.8 7.6 10.2 4.6 C12.8 1.6 18.4 2.8 17.6 8.2 C17 12.2 14.2 15.2 15.2 18.6 C15.8 20.8 18.6 21.4 20.4 19.4'),
    s5: P('M2.8 6 C4.2 4.6 6 5 6 7.4 V18.4 M6 8.4 C6 4.4 10.8 4.4 10.8 8.4 V18.4 M10.8 8.4 C10.8 4.4 15.6 4.4 15.6 8.4 V14.6 C15.6 19 17.4 21 20 21.6 M15.6 12.4 C18.4 9.2 22.2 11.4 20.2 15.4 C19 17.6 16.6 18.6 14.4 21.8'),
    s6: P('M3.6 20.2 H20.4 M3.6 15.8 H8.4 C6.2 13.6 6.4 7.6 12 7.6 C17.6 7.6 17.8 13.6 15.6 15.8 H20.4'),
    s7: P('M2.8 6 C4.2 4.6 6 5 6 7.4 V18.4 M6 8.4 C6 4.4 10.8 4.4 10.8 8.4 V18.4 M10.8 8.4 C10.8 4.4 15.6 4.4 15.6 8.4 V17 C15.6 19.6 17.4 20.4 20.4 19.2 M17.6 16.2 L20.4 19.2 L17.2 21.6'),
    s8: P('M4 20 L20 4 M12.4 4 H20 V11.6 M6.6 10.6 L13.4 17.4'),
    s9: P('M2.8 5.4 C4.2 4.2 6 4.8 6 7.4 V17.6 M6 8.4 C6 3.8 11.8 3.4 11.8 8.6 V15.6 C11.8 20.4 16.4 21.6 18.8 19.2 C21.2 16.8 20 12.6 16.8 12.8 C13.4 13 12.8 18.2 9.6 21.4'),
    s10: P('M2.6 10.2 L6.6 6.8 L10.6 10.2 L14.6 6.8 L18.6 10.2 L21.4 7.8 M2.6 17 L6.6 13.6 L10.6 17 L14.6 13.6 L18.6 17 L21.4 14.6'),
    s11: P('M4.8 3.2 C10.2 7.6 10.2 16.4 4.8 20.8 M19.2 3.2 C13.8 7.6 13.8 16.4 19.2 20.8 M5.4 12 H18.6'),
    // aspectos
    conj: C(9.6, 14.4, 4.6) + P('M13 11 L19.6 4.4'),
    opos: C(6.6, 17.4, 3.4) + C(17.4, 6.6, 3.4) + P('M9 15 L15 9'),
    trig: P('M12 3.6 L20.8 19 H3.2Z'),
    quad: P('M5 5 H19 V19 H5Z'),
    sext: P('M12 3 V21 M4.2 7.5 L19.8 16.5 M4.2 16.5 L19.8 7.5'),
    quin: P('M4.6 4.6 H19.4 M5.8 19.4 L12 8 L18.2 19.4'),
    ssex: P('M5.8 4.6 L12 16 L18.2 4.6 M4.6 19.4 H19.4'),
    squa: P('M19.6 5.6 L4.6 19.2 H19.6'),
    sesq: P('M12.6 3.4 H20.4 V11.2 H12.6Z M3.6 20.4 L11 13 M3.6 20.4 H13.2'),
    qnt: C(11, 10.6, 6.6) + P('M14.4 15 L20.4 21'),
  };
  const ALIAS = { ac: 'asc', meio: 'mc' };
  function corpo(id) { id = ALIAS[id] || id; return G[id] || (typeof id === 'number' ? G['s' + id] : ''); }
  function svg(id, o = {}) {
    const tam = o.tam || 22, cor = o.cor || 'currentColor', tr = o.traco || 2.1;
    return `<svg class="glifo ${o.classe || ''}" viewBox="0 0 24 24" width="${tam}" height="${tam}" aria-hidden="true" fill="none" stroke="${cor}" stroke-width="${tr}" stroke-linecap="round" stroke-linejoin="round" style="--gcor:${cor}">${corpo(id)}</svg>`;
  }
  // grupo posicionado (centro x,y) para dentro de um SVG maior
  function g(id, x, y, tam, cor, tr = 2.1, extra = '') {
    const s = tam / 24;
    return `<g ${extra} transform="translate(${(x - tam / 2).toFixed(2)} ${(y - tam / 2).toFixed(2)}) scale(${s.toFixed(4)})" fill="none" stroke="${cor}" stroke-width="${tr}" stroke-linecap="round" stroke-linejoin="round">${corpo(id).replace(/class="ch"/g, `fill="${cor}" stroke="none"`)}</g>`;
  }
  // CSS: o ponto central (class ch) é cheio
  const st = document.createElement('style'); st.textContent = '.glifo .ch{fill:var(--gcor);stroke:none}'; (document.head || document.documentElement).appendChild(st);
  // Path2D para desenhar o glifo num canvas (fundo animado)
  function path2d(id) {
    const s = corpo(id), p = new Path2D();
    s.replace(/<path d="([^"]+)"/g, (_, d) => { p.addPath(new Path2D(d)); return ''; });
    s.replace(/<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"/g, (_, x, y, r) => { p.moveTo(+x + +r, +y); p.arc(+x, +y, +r, 0, Math.PI * 2); return ''; });
    return p;
  }
  window.Glifos = { svg, g, path2d, ids: Object.keys(G) };
})();
