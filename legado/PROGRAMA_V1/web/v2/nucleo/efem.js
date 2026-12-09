// ASTRAL V2 · motor de efemérides em JavaScript (Claude, 02/12/2026).
// Tradução fiel de astral/efemerides.py (VSOP87D truncada + Meeus 47 para a Lua + Meeus 37 para Plutão, nodo verdadeiro
// osculante, Lilith média, casas Placidus/Igual/Signo inteiro, fuso e horário de verão do Brasil pela tzdb local).
// Conferido contra o motor Python (que já foi conferido com a Swiss Ephemeris): ver ferramentas/conferir_motor_js.py.
// Sem internet e sem biblioteca de fora: usa window.ASTRAL_EFEM, ASTRAL_FUSOS e ASTRAL_CIDADES (arquivos dados_*.js).
'use strict';
(() => {
  const R = Math.PI / 180, n360 = x => ((x % 360) + 360) % 360;
  const sd = x => Math.sin(x * R), cd = x => Math.cos(x * R);
  const SIGNOS = [['Áries', 'fogo', 'cardinal'], ['Touro', 'terra', 'fixo'], ['Gêmeos', 'ar', 'mutável'], ['Câncer', 'água', 'cardinal'],
    ['Leão', 'fogo', 'fixo'], ['Virgem', 'terra', 'mutável'], ['Libra', 'ar', 'cardinal'], ['Escorpião', 'água', 'fixo'],
    ['Sagitário', 'fogo', 'mutável'], ['Capricórnio', 'terra', 'cardinal'], ['Aquário', 'ar', 'fixo'], ['Peixes', 'água', 'mutável']];
  const CORPOS = [['sol', 'Sol'], ['lua', 'Lua'], ['mer', 'Mercúrio'], ['ven', 'Vênus'], ['mar', 'Marte'], ['jup', 'Júpiter'],
    ['sat', 'Saturno'], ['ura', 'Urano'], ['net', 'Netuno'], ['plu', 'Plutão'], ['nod', 'Nodo Norte'], ['lil', 'Lilith']];
  const EL = {
    mer: [0.38709927, 0.00000037, 0.20563593, 0.00001906, 7.00497902, -0.00594749, 252.25032350, 149472.67411175, 77.45779628, 0.16047689, 48.33076593, -0.12534081],
    ven: [0.72333566, 0.00000390, 0.00677672, -0.00004107, 3.39467605, -0.00078890, 181.97909950, 58517.81538729, 131.60246718, 0.00268329, 76.67984255, -0.27769418],
    ter: [1.00000261, 0.00000562, 0.01671123, -0.00004392, -0.00001531, -0.01294668, 100.46457166, 35999.37244981, 102.93768193, 0.32327364, 0.0, 0.0],
    mar: [1.52371034, 0.00001847, 0.09339410, 0.00007882, 1.84969142, -0.00813131, -4.55343205, 19140.30268499, -23.94362959, 0.44441088, 49.55953891, -0.29257343],
    jup: [5.20288700, -0.00011607, 0.04838624, -0.00013253, 1.30439695, -0.00183714, 34.39644051, 3034.74612775, 14.72847983, 0.21252668, 100.47390909, 0.20469106],
    sat: [9.53667594, -0.00125060, 0.05386179, -0.00050991, 2.48599187, 0.00193609, 49.95424423, 1222.49362201, 92.59887831, -0.41897216, 113.66242448, -0.28867794],
    ura: [19.18916464, -0.00196176, 0.04725744, -0.00004397, 0.77263783, -0.00242939, 313.23810451, 428.48202785, 170.95427630, 0.40805281, 74.01692503, 0.04240589],
    net: [30.06992276, 0.00026291, 0.00859048, 0.00005105, 1.77004347, 0.00035372, -55.12002969, 218.45945325, 44.96476227, -0.32241464, 131.78422574, -0.00508664],
    plu: [39.48211675, -0.00031596, 0.24882730, 0.00005170, 17.14001206, 0.00004818, 238.92903833, 145.20780515, 224.06891629, -0.04062942, 110.30393684, -0.01183482],
  };
  const DT = [[1800, 13.7], [1810, 12.5], [1820, 11.9], [1830, 7.1], [1840, 5.4], [1850, 6.8], [1860, 7.7], [1870, 1.6], [1880, -5.4],
    [1890, -5.9], [1900, -2.7], [1910, 10.5], [1920, 21.2], [1930, 24.0], [1940, 24.3], [1950, 29.1], [1960, 33.2], [1970, 40.2],
    [1980, 50.5], [1990, 56.9], [2000, 63.8], [2010, 66.1], [2020, 69.4], [2030, 71.0], [2050, 75.0], [2100, 93.0]];
  const TAB = () => window.ASTRAL_EFEM;

  function jdDe(ano, mes, dia, horaUT) {
    let y = ano, m = mes; if (m <= 2) { y -= 1; m += 12; }
    const a = Math.floor(y / 100), jul = (ano < 1582) || (ano === 1582 && (mes < 10 || (mes === 10 && dia < 15)));
    const b = jul ? 0 : 2 - a + Math.floor(a / 4);
    return Math.floor(365.25 * (y + 4716)) + Math.floor(30.6001 * (m + 1)) + dia + b - 1524.5 + horaUT / 24;
  }
  const parab = y => { const u = (y - 1820) / 100; return -20 + 32 * u * u; };
  function deltaT(y) {
    if (y < DT[0][0]) {
      if (y < -500) return parab(y);
      if (y < 500) { const u = y / 100; return 10583.6 - 1014.41 * u + 33.78311 * u ** 2 - 5.952053 * u ** 3 - 0.1798452 * u ** 4 + 0.022174192 * u ** 5 + 0.0090316521 * u ** 6; }
      if (y < 1600) { const u = (y - 1000) / 100; return 1574.2 - 556.01 * u + 71.23472 * u ** 2 + 0.319781 * u ** 3 - 0.8503463 * u ** 4 - 0.005050998 * u ** 5 + 0.0083572073 * u ** 6; }
      if (y < 1700) { const x = y - 1600; return 120 - 0.9808 * x - 0.01532 * x * x + x ** 3 / 7129; }
      const x = y - 1700; return 8.83 + 0.1603 * x - 0.0059285 * x * x + 0.00013336 * x ** 3 - x ** 4 / 1174000;
    }
    for (let i = 0; i < DT.length - 1; i++) { const [a0, v0] = DT[i], [a1, v1] = DT[i + 1]; if (y <= a1) return v0 + (v1 - v0) * (y - a0) / (a1 - a0); }
    return DT[DT.length - 1][1] + parab(y) - parab(DT[DT.length - 1][0]);
  }
  const jdTT = jd => jd + deltaT(2000 + (jd - 2451545) / 365.25) / 86400;

  function kepler(Mdeg, e) {
    const M = ((((Mdeg + 180) % 360) + 360) % 360 - 180) * R; let E = M + e * Math.sin(M);
    for (let i = 0; i < 30; i++) { const d = (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E)); E -= d; if (Math.abs(d) < 1e-12) break; }
    return E;
  }
  function helio(k, T) {
    const [a0, da, e0, de, i0, di, L0, dL, p0, dp, n0, dn] = EL[k];
    const a = a0 + da * T, e = e0 + de * T, I = i0 + di * T, L = L0 + dL * T, peri = p0 + dp * T, nodo = n0 + dn * T, w = peri - nodo;
    const E = kepler(L - peri, e), xp = a * (Math.cos(E) - e), yp = a * Math.sqrt(1 - e * e) * Math.sin(E);
    const cw = cd(w), sw = sd(w), cn = cd(nodo), sn = sd(nodo), ci = cd(I), si = sd(I);
    return [(cw * cn - sw * sn * ci) * xp + (-sw * cn - cw * sn * ci) * yp, (cw * sn + sw * cn * ci) * xp + (-sw * sn + cw * cn * ci) * yp, sw * si * xp + cw * si * yp];
  }
  const prec = T => (5028.796195 * T + 1.1054348 * T * T) / 3600;
  function nutacao(T) {
    const om = 125.04452 - 1934.136261 * T, ls = 280.4665 + 36000.7698 * T, lm = 218.3165 + 481267.8813 * T;
    return [(-17.20 * sd(om) - 1.32 * sd(2 * ls) - 0.23 * sd(2 * lm) + 0.21 * sd(2 * om)) / 3600,
      (9.20 * cd(om) + 0.57 * cd(2 * ls) + 0.10 * cd(2 * lm) - 0.09 * cd(2 * om)) / 3600];
  }
  const obliq = T => 23 + 26 / 60 + 21.448 / 3600 - (46.8150 * T + 0.00059 * T * T - 0.001813 * T ** 3) / 3600;
  function vsop(k, tau) {
    const s = TAB().vsop[k], res = [];
    for (const nome of ['L', 'B', 'R']) {
      let tot = 0, tn = 1;
      for (const serie of s[nome]) { let soma = 0; for (const [a, b, c] of serie) soma += a * Math.cos(b + c * tau); tot += soma * tn; tn *= tau; }
      res.push(tot);
    }
    return [((res[0] % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI), res[1], res[2]];
  }
  const xyz = (L, B, Rr) => [Rr * Math.cos(B) * Math.cos(L), Rr * Math.cos(B) * Math.sin(L), Rr * Math.sin(B)];
  function plutaoJ2000(T) {
    const p = TAB().plutao, J = 34.35 + 3034.9057 * T, S = 50.08 + 1222.1138 * T, P = 238.96 + 144.96 * T;
    let cl = 0, cb = 0, cr = 0;
    for (let n = 0; n < p.arg.length; n++) {
      const [i, j, k] = p.arg[n], a = (i * J + j * S + k * P) * R, sa = Math.sin(a), ca = Math.cos(a);
      cl += p.lon[n][0] * sa + p.lon[n][1] * ca; cb += p.lat[n][0] * sa + p.lat[n][1] * ca; cr += p.rad[n][0] * sa + p.rad[n][1] * ca;
    }
    return [238.958116 + 144.96 * T + cl / 1e6, -3.908239 + cb / 1e6, 40.7241346 + cr / 1e7];
  }
  const okVsop = T => T >= -10 && T <= 2, okPlu = T => T >= -1.15 && T <= 0.99;
  function solVsop(T) {
    const [L, B, Rr] = vsop('ter', T / 10);
    let lam = L / R + 180; const beta = -B / R;
    lam += -0.09033 / 3600; lam += nutacao(T)[0] - 20.4898 / 3600 / Rr;
    return [n360(lam), beta, Rr];
  }
  function planetaVsop(cid, T) {
    const tau = T / 10, [Le, Be, Re] = vsop('ter', tau), [xe, ye, ze] = xyz(Le, Be, Re);
    let tl = 0, dx = 0, dy = 0, dz = 0, dist = 0;
    for (let it = 0; it < 3; it++) {
      const t2 = tau - tl / 365250; let x, y, z;
      if (cid === 'plu') { let [l, b, r] = plutaoJ2000(t2 * 10); l += prec(t2 * 10);[x, y, z] = xyz(l * R, b * R, r); }
      else[x, y, z] = xyz(...vsop(cid, t2));
      dx = x - xe; dy = y - ye; dz = z - ze; dist = Math.sqrt(dx * dx + dy * dy + dz * dz); tl = 0.0057755183 * dist;
    }
    let lam = Math.atan2(dy, dx) / R; const beta = Math.atan2(dz, Math.sqrt(dx * dx + dy * dy)) / R;
    lam += -0.09033 / 3600;
    const sol = n360(Le / R + 180), e = 0.016708634 - 0.000042037 * T, pi_ = 102.93735 + 1.71946 * T, k = 20.49552 / 3600;
    const cb = Math.max(1e-9, cd(beta));
    lam += (-k * cd(sol - lam) + e * k * cd(pi_ - lam)) / cb;
    return [n360(lam + nutacao(T)[0]), beta, dist];
  }
  function luaArgs(T) {
    return [n360(218.3164477 + 481267.88123421 * T - 0.0015786 * T * T + T ** 3 / 538841 - T ** 4 / 65194000),
      n360(297.8501921 + 445267.1114034 * T - 0.0018819 * T * T + T ** 3 / 545868 - T ** 4 / 113065000),
      n360(357.5291092 + 35999.0502909 * T - 0.0001536 * T * T + T ** 3 / 24490000),
      n360(134.9633964 + 477198.8675055 * T + 0.0087414 * T * T + T ** 3 / 69699 - T ** 4 / 14712000),
      n360(93.2720950 + 483202.0175233 * T - 0.0036539 * T * T - T ** 3 / 3526000 + T ** 4 / 863310000)];
  }
  function luaPos(T) {
    const tb = TAB(), [Lm, D, M, Mm, F] = luaArgs(T), E = 1 - 0.002516 * T - 0.0000074 * T * T;
    let sl = 0, sr = 0, sb = 0;
    for (const [d, m, mm, f, cl, cr] of tb.lua_lr) { const arg = (d * D + m * M + mm * Mm + f * F) * R, fe = E ** Math.abs(m); sl += cl * fe * Math.sin(arg); sr += cr * fe * Math.cos(arg); }
    for (const [d, m, mm, f, cb] of tb.lua_b) sb += cb * (E ** Math.abs(m)) * Math.sin((d * D + m * M + mm * Mm + f * F) * R);
    const A1 = 119.75 + 131.849 * T, A2 = 53.09 + 479264.290 * T, A3 = 313.45 + 481266.484 * T;
    sl += 3958 * sd(A1) + 1962 * sd(Lm - F) + 318 * sd(A2);
    sb += -2235 * sd(Lm) + 382 * sd(A3) + 175 * sd(A1 - F) + 175 * sd(A1 + F) + 127 * sd(Lm - Mm) - 115 * sd(Lm + Mm);
    return [n360(Lm + sl / 1e6), sb / 1e6, 385000.56 + sr / 1000];
  }
  const luaXyz = T => { const [l, b, r] = luaPos(T); return xyz(l * R, b * R, r); };
  function nodoVerdadeiro(T) {
    const h = 0.02 / 36525, [x0, y0, z0] = luaXyz(T), [x1, y1, z1] = luaXyz(T - h), [x2, y2, z2] = luaXyz(T + h);
    const vx = x2 - x1, vy = y2 - y1, vz = z2 - z1, hx = y0 * vz - z0 * vy, hy = z0 * vx - x0 * vz;
    return n360(Math.atan2(hx, -hy) / R);
  }
  function lilith(T) {
    const apo = n360(83.3532465 + 4069.0137287 * T - 0.0103200 * T * T - T ** 3 / 80053 + T ** 4 / 18999000 + 180);
    const om = n360(125.0445479 - 1934.1362891 * T + 0.0020754 * T * T + T ** 3 / 467441 - T ** 4 / 60616000), i = 5.1453964, u = apo - om;
    return n360(om + Math.atan2(sd(u) * cd(i), cd(u)) / R);
  }
  function lonCorpo(cid, jt) {
    const T = (jt - 2451545) / 36525, dpsi = nutacao(T)[0];
    if (cid === 'lua') return n360(luaPos(T)[0] + dpsi);
    if (cid === 'nod') return n360(nodoVerdadeiro(T) + dpsi);
    if (cid === 'lil') return n360(lilith(T) + dpsi);
    if (okVsop(T)) {
      if (cid === 'sol') return solVsop(T)[0];
      if (cid !== 'plu' || okPlu(T)) return planetaVsop(cid, T)[0];
    }
    const [xe, ye] = helio('ter', T);
    if (cid === 'sol') return n360(Math.atan2(-ye, -xe) / R + prec(T) + dpsi - 0.00569);
    let [x, y, z] = helio(cid, T); const dist = Math.hypot(x - xe, y - ye, z);
    [x, y] = helio(cid, T - dist * 0.0057755183 / 36525);
    return n360(Math.atan2(y - ye, x - xe) / R + prec(T) + dpsi - 0.0057);
  }
  function posicoes(jd, ids) {
    const jt = jdTT(jd), out = {};
    for (const [cid] of CORPOS) {
      if (ids && !ids.includes(cid)) continue;
      const a = lonCorpo(cid, jt - 0.025), b = lonCorpo(cid, jt + 0.025), l0 = lonCorpo(cid, jt);
      out[cid] = [l0, ((((b - a + 180) % 360) + 360) % 360 - 180) / 0.05];
    }
    return out;
  }
  function tempoSideral(jd, lonL) {
    const T = (jd - 2451545) / 36525; let g = 280.46061837 + 360.98564736629 * (jd - 2451545) + 0.000387933 * T * T - T ** 3 / 38710000;
    const [dpsi, deps] = nutacao(T); g += dpsi * cd(obliq(T) + deps); return n360(g + lonL);
  }
  const raLon = (ra, eps) => n360(Math.atan2(sd(ra), cd(ra) * cd(eps)) / R);
  function casas(jd, lat, lonL, sistema = 'placidus') {
    const T = (jd - 2451545) / 36525, eps = obliq(T) + nutacao(T)[1], ramc = tempoSideral(jd, lonL);
    let mc = raLon(ramc, eps); const dd = ((mc - ramc + 180) % 360 + 360) % 360 - 180; if (dd > 90 || dd < -90) mc = n360(mc + 180);
    let asc = n360(Math.atan2(cd(ramc), -(sd(ramc) * cd(eps) + Math.tan(lat * R) * sd(eps))) / R);
    if (n360(asc - mc) > 180) asc = n360(asc + 180);
    if (sistema === 'signo') { const b = Math.floor(asc / 30) * 30; return { asc, mc, cuspides: [...Array(12)].map((_, i) => n360(b + 30 * i)), sistema: 'signo inteiro', aviso: '' }; }
    if (sistema === 'igual' || Math.abs(lat) > 66) return { asc, mc, cuspides: [...Array(12)].map((_, i) => n360(asc + 30 * i)), sistema: 'igual', aviso: sistema === 'placidus' ? 'latitude acima de 66°: usei casas iguais' : '' };
    const phi = lat * R;
    const cusp = f => {
      let lam = raLon(ramc + f * 90, eps);
      for (let i = 0; i < 60; i++) {
        const dec = Math.asin(sd(eps) * sd(lam)), arg = Math.max(-1, Math.min(1, -Math.tan(phi) * Math.tan(dec)));
        const H = Math.acos(arg) / R, ln = raLon(ramc + f * H, eps);
        if (Math.abs(((ln - lam + 180) % 360 + 360) % 360 - 180) < 1e-9) { lam = ln; break; } lam = ln;
      }
      return lam;
    };
    const c11 = cusp(1 / 3), c12 = cusp(2 / 3), c9 = cusp(-1 / 3), c8 = cusp(-2 / 3);
    return { asc, mc, cuspides: [asc, n360(c8 + 180), n360(c9 + 180), n360(mc + 180), n360(c11 + 180), n360(c12 + 180), n360(asc + 180), c8, c9, mc, c11, c12], sistema: 'placidus', aviso: '' };
  }
  const signoIdx = l => Math.floor(n360(l) / 30);
  function casaDe(lon, cus) { for (let i = 0; i < 12; i++) { const a = cus[i], b = cus[(i + 1) % 12]; if (n360(lon - a) < n360(b - a)) return i + 1; } return 12; }
  function fmtGrau(lon) { const x = n360(lon) % 30; let d = Math.floor(x), m = Math.floor((x - d) * 60 + 1e-9); return `${d}°${String(m).padStart(2, '0')}'`; }

  // ---- fuso histórico (tzdb local)
  function offUtc(zona, segUtc) { const tr = window.ASTRAL_FUSOS.zonas[zona]; let off = tr[0][1]; for (const [t, o] of tr) { if (t <= segUtc) off = o; else break; } return off; }
  function fusoLocal(zona, ano, mes, dia, hora) {
    const Z = window.ASTRAL_FUSOS && window.ASTRAL_FUSOS.zonas;
    if (!Z || !Z[zona]) return [null, `zona ${zona} não está na tabela local`];
    const loc = Date.UTC(ano, mes - 1, dia) / 1000 + Math.round(hora * 60) * 60;
    const cands = [...new Set(Z[zona].map(t => t[1]))].sort((a, b) => a - b);
    const val = cands.filter(o => offUtc(zona, loc - o) === o);
    if (val.length === 1) return [val[0] / 3600, ''];
    if (!val.length) { const o = offUtc(zona, loc - cands[0]); return [o / 3600, 'essa hora não existiu nesse dia (relógio adiantado no horário de verão)']; }
    return [Math.min(...val) / 3600, 'essa hora aconteceu duas vezes (fim do horário de verão); usei o horário padrão'];
  }
  // ---- cidades (IBGE)
  const semAcento = s => String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();
  let indice = null;
  function buscarCidades(txt, max = 8) {
    const C = window.ASTRAL_CIDADES; if (!C) return [];
    if (!indice) indice = C.c.map(c => semAcento(c[0]));
    let q = semAcento(txt), uf = '';
    const m = q.match(/^(.*?)[\s,/-]+([a-z]{2})$/); if (m && C.c.some(c => c[1].toLowerCase() === m[2])) { q = m[1].trim(); uf = m[2].toUpperCase(); }
    if (!q) return [];
    const res = [];
    C.c.forEach((c, i) => {
      if (uf && c[1] !== uf) return;
      const n = indice[i]; let p = -1;
      if (n === q) p = 0; else if (n.startsWith(q)) p = 1; else if (n.includes(q)) p = 2;
      if (p >= 0) res.push([p, n.length, c]);
    });
    res.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    return res.slice(0, max).map(([, , c]) => ({ nome: c[0], uf: c[1], lat: c[2], lon: c[3], zona: C.zonas[c[4]] }));
  }

  window.Efem = { SIGNOS, CORPOS, n360, jdDe, jdTT, deltaT, lonCorpo, posicoes, casas, signoIdx, casaDe, fmtGrau, fusoLocal, buscarCidades, semAcento,
    precisaoAviso: jd => { const T = (jd - 2451545) / 36525; return !okVsop(T) ? 'data fora de 1000–2200: precisão reduzida' : (!okPlu(T) ? 'Plutão com precisão reduzida fora de 1885–2099' : ''); } };
})();
