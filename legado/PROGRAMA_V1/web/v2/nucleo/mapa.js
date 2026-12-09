// ASTRAL V2 · montagem do mapa (Claude, 02/12/2026): pontos, casas, aspectos (maiores e menores, aplicativo/separativo),
// regentes, dignidades, equilíbrio de elementos e sinastria. Usa window.Efem (efem.js). Tudo calculado, nada de texto fixo por pessoa.
'use strict';
(() => {
  const E = window.Efem, n360 = E.n360;
  const ASPECTOS = [
    { id: 'conj', nome: 'Conjunção', ang: 0, orbe: 8, nat: 'fusão', maior: true },
    { id: 'opos', nome: 'Oposição', ang: 180, orbe: 8, nat: 'tensão', maior: true },
    { id: 'trig', nome: 'Trígono', ang: 120, orbe: 7, nat: 'fluxo', maior: true },
    { id: 'quad', nome: 'Quadratura', ang: 90, orbe: 7, nat: 'tensão', maior: true },
    { id: 'sext', nome: 'Sextil', ang: 60, orbe: 5, nat: 'fluxo', maior: true },
    { id: 'quin', nome: 'Quincúncio', ang: 150, orbe: 3, nat: 'ajuste' },
    { id: 'ssex', nome: 'Semissextil', ang: 30, orbe: 2, nat: 'ajuste' },
    { id: 'squa', nome: 'Semiquadratura', ang: 45, orbe: 2, nat: 'tensão' },
    { id: 'sesq', nome: 'Sesquiquadratura', ang: 135, orbe: 2, nat: 'tensão' },
    { id: 'qnt', nome: 'Quintil', ang: 72, orbe: 2, nat: 'talento' },
  ];
  const REGENTE = ['mar', 'ven', 'mer', 'lua', 'sol', 'mer', 'ven', 'plu', 'jup', 'sat', 'ura', 'net'];
  const REG_TRAD = ['mar', 'ven', 'mer', 'lua', 'sol', 'mer', 'ven', 'mar', 'jup', 'sat', 'sat', 'jup'];
  const DOMICILIO = { sol: [4], lua: [3], mer: [2, 5], ven: [1, 6], mar: [0, 7], jup: [8, 11], sat: [9, 10], ura: [10], net: [11], plu: [7] };
  const EXALT = { sol: 0, lua: 1, mer: 5, ven: 11, mar: 9, jup: 3, sat: 6 };
  const NOMES = Object.fromEntries(E.CORPOS.map(([i, n]) => [i, n]).concat([['asc', 'Ascendente'], ['mc', 'Meio do Céu'], ['dsc', 'Descendente'], ['fc', 'Fundo do Céu']]));

  function dignidade(id, s) {
    const dom = DOMICILIO[id]; if (!dom) return '';
    if (dom.includes(s)) return 'domicílio';
    if (dom.some(d => (d + 6) % 12 === s)) return 'exílio';
    if (EXALT[id] === s) return 'exaltação';
    if (EXALT[id] != null && (EXALT[id] + 6) % 12 === s) return 'queda';
    return '';
  }
  const dif = (a, b) => { const d = Math.abs(n360(a - b)); return d > 180 ? 360 - d : d; };

  function orbeDe(asp, a, b) {
    let o = asp.orbe; if (asp.maior && ['sol', 'lua'].some(x => x === a || x === b)) o += 2;
    if (asp.maior && ['asc', 'mc'].some(x => x === a || x === b)) o -= 1;
    return o;
  }
  // aspecto entre duas longitudes; vA/vB em graus/dia para saber se está se aproximando (aplicativo)
  function aspectoEntre(la, lb, idA, idB, vA = 0, vB = 0, menores = true) {
    const d = dif(la, lb);
    let melhor = null;
    for (const asp of ASPECTOS) {
      if (!menores && !asp.maior) continue;
      const orb = Math.abs(d - asp.ang), lim = orbeDe(asp, idA, idB);
      if (orb <= lim && (!melhor || orb < melhor.orbe)) {
        const d2 = dif(la + vA * 0.1, lb + vB * 0.1), apl = Math.abs(d2 - asp.ang) < orb;
        melhor = { tipo: asp.id, nome: asp.nome, nat: asp.nat, ang: asp.ang, orbe: orb, forca: Math.max(0, 1 - orb / lim), aplicativo: apl, a: idA, b: idB };
      }
    }
    return melhor;
  }

  function horaDec(h) { const [hh, mm] = String(h || '12:00').split(':').map(Number); return (hh || 0) + (mm || 0) / 60; }

  // pessoa: {nome, data:'AAAA-MM-DD', hora:'HH:MM', cidade:{nome,uf,lat,lon,zona}, sistema?, fuso? (número, se manual)}
  function calcular(p) {
    const [a, m, d] = String(p.data).split('-').map(Number), h = horaDec(p.hora);
    const c = p.cidade || {}; let fuso = (p.fuso !== '' && p.fuso != null && !isNaN(+p.fuso)) ? +p.fuso : null, avisoFuso = '';
    if (fuso == null) { const [f, av] = E.fusoLocal(c.zona || 'America/Sao_Paulo', a, m, d, h); fuso = f == null ? -3 : f; avisoFuso = av; }
    const jd = E.jdDe(a, m, d, h - fuso), pos = E.posicoes(jd);
    const cs = E.casas(jd, +c.lat, +c.lon, p.sistema || 'placidus'), cus = cs.cuspides;
    const pontos = E.CORPOS.map(([id, nome]) => {
      const [lon, vel] = pos[id], s = E.signoIdx(lon);
      return { id, nome, lon, vel, retro: vel < 0 && !['nod', 'lil'].includes(id), signo: s, casa: E.casaDe(lon, cus), dign: dignidade(id, s) };
    });
    pontos.push({ id: 'asc', nome: 'Ascendente', lon: cs.asc, vel: 0, signo: E.signoIdx(cs.asc), casa: 1, angulo: true });
    pontos.push({ id: 'mc', nome: 'Meio do Céu', lon: cs.mc, vel: 0, signo: E.signoIdx(cs.mc), casa: 10, angulo: true });
    const por = Object.fromEntries(pontos.map(x => [x.id, x]));
    const aspectos = [];
    for (let i = 0; i < pontos.length; i++) for (let j = i + 1; j < pontos.length; j++) {
      const A = pontos[i], B = pontos[j];
      if ((A.id === 'nod' && B.id === 'lil') || (A.angulo && B.angulo)) continue;
      const x = aspectoEntre(A.lon, B.lon, A.id, B.id, A.vel, B.vel); if (x) aspectos.push(x);
    }
    // equilíbrio (planetas pessoais pesam mais), regentes, casas
    const peso = { sol: 3, lua: 3, asc: 3, mer: 2, ven: 2, mar: 2, jup: 1, sat: 1, ura: .5, net: .5, plu: .5, mc: 1 };
    const elem = { fogo: 0, terra: 0, ar: 0, 'água': 0 }, modo = { cardinal: 0, fixo: 0, 'mutável': 0 };
    pontos.forEach(x => { const w = peso[x.id] || 0; elem[E.SIGNOS[x.signo][1]] += w; modo[E.SIGNOS[x.signo][2]] += w; });
    const casas = cus.map((lon, i) => {
      const s = E.signoIdx(lon), reg = REGENTE[s];
      return { n: i + 1, lon, signo: s, regente: reg, regenteTrad: REG_TRAD[s], regenteCasa: por[reg] ? por[reg].casa : null,
        ocupantes: pontos.filter(x => x.casa === i + 1 && !x.angulo).map(x => x.id) };
    });
    const solAcima = por.sol.casa >= 7;   // Sol nas casas 7–12 = mapa diurno
    return { pessoa: p, jd, fuso, avisoFuso, sistema: cs.sistema, avisoCasas: cs.aviso, avisoPrecisao: E.precisaoAviso(jd), pontos, por, cus, casas, aspectos,
      elem, modo, diurno: solAcima, regenteMapa: REGENTE[por.asc.signo], calculadoEm: new Date().toISOString() };
  }

  // sinastria: aspectos entre dois mapas + nota de 0 a 100 (afeto, atração, convivência, conversa)
  function sinastria(A, B) {
    const ids = ['sol', 'lua', 'mer', 'ven', 'mar', 'jup', 'sat', 'asc'];
    const lista = [];
    ids.forEach(a => ids.forEach(b => { const x = aspectoEntre(A.por[a].lon, B.por[b].lon, a, b, 0, 0, false); if (x) lista.push(x); }));
    const peso = (a, b) => (['sol', 'lua', 'ven', 'mar', 'asc'].includes(a) ? 1.5 : 1) * (['sol', 'lua', 'ven', 'mar', 'asc'].includes(b) ? 1.5 : 1);
    const temas = { afeto: [['lua', 'lua'], ['ven', 'lua'], ['lua', 'ven'], ['sol', 'lua'], ['lua', 'sol'], ['ven', 'ven']],
      atracao: [['ven', 'mar'], ['mar', 'ven'], ['mar', 'mar'], ['sol', 'mar'], ['mar', 'sol']],
      convivencia: [['sat', 'sol'], ['sol', 'sat'], ['sat', 'lua'], ['lua', 'sat'], ['asc', 'asc'], ['sol', 'asc'], ['asc', 'sol']],
      conversa: [['mer', 'mer'], ['mer', 'sol'], ['sol', 'mer'], ['mer', 'lua'], ['lua', 'mer']] };
    const val = x => (x.nat === 'fluxo' ? 1 : x.nat === 'fusão' ? (['sat', 'mar'].includes(x.a) || ['sat', 'mar'].includes(x.b) ? 0.3 : 0.9) : -0.7) * x.forca;
    let tot = 0; lista.forEach(x => tot += val(x) * peso(x.a, x.b));
    const notaT = {};
    for (const [t, pares] of Object.entries(temas)) {
      let s = 0, n = 0; lista.forEach(x => { if (pares.some(([a, b]) => a === x.a && b === x.b)) { s += val(x); n++; } });
      const el = t === 'afeto' ? elemComp(A.por.lua.signo, B.por.lua.signo) : t === 'atracao' ? elemComp(A.por.ven.signo, B.por.mar.signo) : t === 'conversa' ? elemComp(A.por.mer.signo, B.por.mer.signo) : elemComp(A.por.sol.signo, B.por.sol.signo);
      notaT[t] = Math.round(Math.max(5, Math.min(98, 55 + s * 18 + el * 10)));
    }
    const nota = Math.round(Math.max(5, Math.min(98, 52 + tot * 4 + elemComp(A.por.sol.signo, B.por.sol.signo) * 8)));
    return { nota, temas: notaT, aspectos: lista.sort((x, y) => y.forca - x.forca) };
  }
  // compatibilidade clássica de elementos: mesmo elemento ou complementares (fogo-ar, terra-água) somam
  function elemComp(s1, s2) {
    const e1 = E.SIGNOS[s1][1], e2 = E.SIGNOS[s2][1];
    if (e1 === e2) return 1;
    const par = [e1, e2].sort().join('-');
    if (par === 'ar-fogo' || par === 'terra-água') return 0.8;
    const d = Math.abs(s1 - s2) % 12, dd = Math.min(d, 12 - d);
    return dd === 6 ? 0.2 : dd === 3 ? -0.6 : -0.2;
  }

  window.Mapa = { ASPECTOS, REGENTE, REG_TRAD, NOMES, calcular, sinastria, aspectoEntre, elemComp, dif, dignidade, horaDec };
})();
