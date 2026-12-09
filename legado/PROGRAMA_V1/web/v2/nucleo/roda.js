// ASTRAL V2 · roda do mapa (Claude, 02/12/2026). MESMO desenho que o doug aprovou (astral/formatos.py roda_svg: fundo roxo-escuro,
// setores dos signos com a cor do elemento, borda dourada, casas com ângulos dourados, aspectos coloridos no centro),
// agora com os glifos novos de traço grosso, pontos clicáveis e a animação de abertura em batidas (pedido de 02/12).
'use strict';
(() => {
  const E = window.Efem, n360 = E.n360;
  const COR_EL = { fogo: '#e0a077', terra: '#a8b88a', ar: '#9ec4dc', 'água': '#a9b1dc' };
  const COR_ASP = { conj: '#d9c27a', opos: '#e08f8f', quad: '#e08f8f', trig: '#8fb2dc', sext: '#8fc9a0', quin: '#c9a0dc', ssex: '#a8c8a0', squa: '#d9a08b', sesq: '#d9a08b', qnt: '#e3c98f' };
  const DASH = { conj: '', opos: '', quad: '7 4', trig: '', sext: '1.5 3.5', quin: '9 3 2 3', ssex: '2 3', squa: '4 3', sesq: '4 3', qnt: '6 2 1 2' };
  const ESC = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  function espalhar(lst, sep) {
    const L = lst.map(p => Object.assign({}, p, { pos: p.lon })).sort((a, b) => a.lon - b.lon);
    for (let k = 0; k < 80; k++) {
      let mexeu = false;
      for (let i = 0; i < L.length; i++) {
        const a = L[i], b = L[(i + 1) % L.length], d = n360(b.pos - a.pos);
        if (L.length > 1 && d < sep) { const f = (sep - d) / 2; a.pos -= f; b.pos += f; mexeu = true; }
      }
      if (!mexeu) break;
    }
    return L;
  }

  // m = Mapa.calcular(...); o = {tam, nomes, fora: [pontos de trânsito], menores: true, centro: 'texto'}
  function svg(m, o = {}) {
    const S = o.tam || 640, cx = S / 2, cy = S / 2, fora = o.fora;
    const ext = S / 2 - (fora ? 58 : 10), R0 = ext, R1 = ext - S * 0.075, R4 = S * (fora ? 0.21 : 0.24);
    const Rp = (R1 - 14 + R4) / 2 + 8, asc = m.por.asc.lon;
    const P = (l, r) => [cx + r * Math.cos(Math.PI + (l - asc) * Math.PI / 180), cy - r * Math.sin(Math.PI + (l - asc) * Math.PI / 180)];
    const f = v => v.toFixed(1);
    const o_ = [`<svg class="roda-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${S} ${S}" role="img" aria-label="Mapa de ${ESC(m.pessoa.nome || '')}">`,
      `<defs><radialGradient id="rg-fundo" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#2c2756"/><stop offset="1" stop-color="#1d1a38"/></radialGradient>
       <filter id="rg-brilho" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>`,
      `<g class="r-base" data-ordem="0"><circle class="r-traco" pathLength="1" cx="${cx}" cy="${cy}" r="${R0}" fill="url(#rg-fundo)" stroke="#c9b27a" stroke-opacity=".7" stroke-width="1.6"/>`];
    for (let i = 0; i < 12; i++) {
      const a0 = i * 30, a1 = a0 + 30, [x0, y0] = P(a0, R0), [x1, y1] = P(a1, R0), [x2, y2] = P(a1, R1), [x3, y3] = P(a0, R1), el = E.SIGNOS[i][1];
      o_.push(`<path class="r-setor" data-dica="${E.SIGNOS[i][0]}|Signo de ${el}, ${E.SIGNOS[i][2]}. Clique para ver o que significa." data-signo="${i}" d="M${f(x0)},${f(y0)} A${R0},${R0} 0 0 0 ${f(x1)},${f(y1)} L${f(x2)},${f(y2)} A${R1},${R1} 0 0 1 ${f(x3)},${f(y3)}Z" fill="${COR_EL[el]}" fill-opacity=".2" stroke="#c9b27a" stroke-opacity=".4"/>`);
      const [gx, gy] = P(a0 + 15, (R0 + R1) / 2 + (o.nomes ? 4 : 0));
      o_.push(window.Glifos.g(i, gx, gy, S * 0.04, COR_EL[el], 2.3, `class="r-signo" data-signo="${i}"`));
      if (o.nomes) { const [nx, ny] = P(a0 + 15, (R0 + R1) / 2 - S * 0.026); o_.push(`<text x="${f(nx)}" y="${f(ny)}" text-anchor="middle" dominant-baseline="central" fill="#ece8f6" fill-opacity=".8" font-size="${S * 0.014}">${E.SIGNOS[i][0]}</text>`); }
    }
    // régua de graus (marcas de 5 em 5)
    for (let g = 0; g < 360; g += 5) { const [a, b] = P(g, R1), [c, d] = P(g, R1 - (g % 10 ? 4 : 7)); o_.push(`<line x1="${f(a)}" y1="${f(b)}" x2="${f(c)}" y2="${f(d)}" stroke="#c9b27a" stroke-opacity=".45" stroke-width=".8"/>`); }
    o_.push(`<circle class="r-traco" pathLength="1" cx="${cx}" cy="${cy}" r="${R1}" fill="none" stroke="#c9b27a" stroke-opacity=".55"/>`);
    o_.push(`<circle class="r-traco" pathLength="1" cx="${cx}" cy="${cy}" r="${R4}" fill="#16132a" stroke="#c9b27a" stroke-opacity=".5"/></g>`);
    // casas
    o_.push('<g class="r-casas" data-ordem="1">');
    m.cus.forEach((c, i) => {
      const ang = i % 3 === 0, [a, b] = P(c, R1 - 10), [cc, d] = P(c, R4);
      o_.push(`<line class="r-traco${ang ? ' r-angulo' : ''}" pathLength="1" x1="${f(cc)}" y1="${f(d)}" x2="${f(a)}" y2="${f(b)}" stroke="${ang ? '#d9c27a' : '#ffffff'}" stroke-opacity="${ang ? 1 : .32}" stroke-width="${ang ? 2 : .9}"/>`);
      const w = n360(m.cus[(i + 1) % 12] - c), [hx, hy] = P(c + w / 2, R4 + 11);
      o_.push(`<text class="r-ncasa" data-casa="${i + 1}" data-dica="Casa ${i + 1}|Clique para ver o tema desta casa." x="${f(hx)}" y="${f(hy)}" text-anchor="middle" dominant-baseline="central" fill="#cfc8ef" font-size="${S * 0.017}">${i + 1}</text>`);
    });
    o_.push('</g>');
    // aspectos
    const menores = o.menores !== false;
    o_.push('<g class="r-aspectos" data-ordem="9">');
    const por = m.por, porF = fora ? Object.fromEntries(fora.map(p => [p.id, p])) : null;
    (o.aspectos || m.aspectos).forEach((x, k) => {
      if (x.tipo === 'conj' || (!menores && !Mapa.ASPECTOS.find(a => a.id === x.tipo).maior)) return;
      const pa = (o.aspectos && porF) ? porF[x.a] : por[x.a], pb = por[x.b]; if (!pa || !pb) return;
      const [x1, y1] = P(pa.lon, R4), [x2, y2] = P(pb.lon, R4);
      o_.push(`<line class="r-asp" data-k="${k}" data-tipo="${x.tipo}" data-a="${x.a}" data-b="${x.b}" x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="${COR_ASP[x.tipo]}" stroke-width="${1.1 + x.forca * 1.2}" stroke-dasharray="${DASH[x.tipo]}" stroke-opacity="${Math.max(.45, x.forca).toFixed(2)}"/>`);
    });
    o_.push('</g>');
    // planetas
    const lst = espalhar(m.pontos.filter(q => !q.angulo), S * 0.0135);
    lst.forEach(p => {
      const [a, b] = P(p.lon, R1), [c, d] = P(p.lon, R1 - 9), [gx, gy] = P(p.pos, Rp + 6), [dx, dy] = P(p.pos, Rp - S * 0.036);
      const cor = p.id === 'sol' ? '#f3d27e' : p.id === 'lua' ? '#e6e3ff' : '#ffffff';
      const txt = `${p.nome} em ${E.SIGNOS[p.signo][0]} ${E.fmtGrau(p.lon)}${p.retro ? ' retrógrado' : ''} · casa ${p.casa}${p.dign ? ' · ' + p.dign : ''}`;
      o_.push(`<g class="r-pt" data-id="${p.id}" data-dica="${ESC(p.nome)}|${ESC(txt)}. Clique para ler."><line x1="${f(a)}" y1="${f(b)}" x2="${f(c)}" y2="${f(d)}" stroke="#fff" stroke-width="1.5"/>
        <circle cx="${f(gx)}" cy="${f(gy)}" r="${S * 0.024}" fill="#000" fill-opacity="0"/>${window.Glifos.g(p.id, gx, gy, S * 0.036, cor, 2.2)}
        <text x="${f(dx)}" y="${f(dy)}" text-anchor="middle" dominant-baseline="central" fill="#d6d0f2" font-size="${S * 0.0145}">${Math.floor(p.lon % 30)}°${p.retro ? '℞' : ''}</text></g>`);
    });
    // ângulos AC / MC
    [['asc', 'AC'], ['mc', 'MC']].forEach(([id, nm]) => {
      const [x, y] = P(por[id].lon + 4.5, R1 - S * 0.045);
      o_.push(`<g class="r-pt r-ang" data-id="${id}" data-dica="${por[id].nome}|${E.SIGNOS[por[id].signo][0]} ${E.fmtGrau(por[id].lon)}. Clique para ler."><text x="${f(x)}" y="${f(y)}" text-anchor="middle" dominant-baseline="central" fill="#e8d28a" font-size="${S * 0.019}" font-weight="700">${nm}</text></g>`);
    });
    if (fora) {
      o_.push(`<g class="r-fora" data-ordem="10"><circle cx="${cx}" cy="${cy}" r="${S / 2 - 5}" fill="none" stroke="#d9c27a" stroke-opacity=".35" stroke-dasharray="2 3"/>`);
      espalhar(fora.filter(q => !q.angulo), S * 0.012).forEach(p => {
        const [gx, gy] = P(p.pos, R0 + 26);
        o_.push(`<g class="r-pt r-transito" data-id="t_${p.id}" data-dica="${ESC(p.nome)} no céu|${E.SIGNOS[p.signo][0]} ${E.fmtGrau(p.lon)}${p.retro ? ' retrógrado' : ''}">${window.Glifos.g(p.id, gx, gy, S * 0.03, '#e8d28a', 2)}</g>`);
      });
      o_.push('</g>');
    }
    o_.push(`<g class="r-centro" data-ordem="0"><text x="${cx}" y="${cy - 5}" text-anchor="middle" fill="#e8d28a" fill-opacity=".7" font-size="${S * 0.019}" letter-spacing="4">ASTRAL</text>
      <text x="${cx}" y="${cy + 13}" text-anchor="middle" fill="#cfc8ef" fill-opacity=".65" font-size="${S * 0.0145}">${ESC(o.centro || m.pessoa.nome || 'natal')}</text></g></svg>`);
    return o_.join('');
  }

  // ---- animação de abertura: tum, tum, tum (só na primeira apresentação depois de Calcular; pode pular)
  const espera = ms => new Promise(r => setTimeout(r, ms));
  async function animar(caixa, m, o = {}) {
    const sv = caixa.querySelector('svg'); if (!sv) return;
    let pulou = false; const pular = () => { pulou = true; };
    caixa.classList.add('animando');
    const legenda = o.legenda || (() => { });
    const tudo = sv.querySelectorAll('.r-traco,.r-setor,.r-signo,.r-ncasa,.r-pt,.r-asp,.r-centro');
    tudo.forEach(e => e.classList.add('r-oculto'));
    const bt = o.botaoPular; if (bt) { bt.hidden = false; bt.onclick = pular; }
    const tum = (n = 0) => { if (!pulou && window.Som) window.Som.batida(n); };
    const ver = (els, cls = 'r-surge') => els.forEach(e => { e.classList.remove('r-oculto'); e.classList.add(cls); });
    const passo = async (ms) => { if (!pulou) await espera(ms); };
    try {
      ver(sv.querySelectorAll('.r-centro')); tum(0); await passo(450);
      ver([...sv.querySelectorAll('.r-base .r-traco')], 'r-desenha'); tum(1); await passo(650);
      const setores = [...sv.querySelectorAll('.r-setor')], signos = [...sv.querySelectorAll('.r-signo')];
      for (let i = 0; i < 12; i++) { ver([setores[i], signos[i]]); if (i % 3 === 0) tum(2); await passo(90); }
      ver([...sv.querySelectorAll('.r-casas .r-traco')], 'r-desenha'); ver([...sv.querySelectorAll('.r-ncasa')]); tum(1); await passo(600);
      const ordem = ['sol', 'lua', 'asc', 'mc'];
      for (const id of ordem) {
        const g = sv.querySelector(`.r-pt[data-id="${id}"]`); if (!g) continue;
        ver([g], 'r-destaque'); tum(3);
        const p = m.por[id]; legenda(`${p.nome}: ${E.SIGNOS[p.signo][0]} ${E.fmtGrau(p.lon)}${p.angulo ? '' : ' · casa ' + p.casa}`, id);
        await passo(900);
      }
      const resto = [...sv.querySelectorAll('.r-pt')].filter(g => !ordem.includes(g.dataset.id));
      for (const g of resto) { ver([g], 'r-surge'); tum(2); const p = m.por[g.dataset.id]; if (p) legenda(`${p.nome} em ${E.SIGNOS[p.signo][0]}`, p.id); await passo(260); }
      legenda('Aspectos: as linhas mostram como os planetas conversam', 'asp');
      const asp = [...sv.querySelectorAll('.r-asp')];
      for (let i = 0; i < asp.length; i++) { ver([asp[i]], 'r-desenha'); if (i % 3 === 0) tum(4); await passo(55); }
      await passo(500);
    } finally {
      tudo.forEach(e => e.classList.remove('r-oculto'));
      caixa.classList.remove('animando'); if (bt) bt.hidden = true; legenda('', null);
      if (window.Som) window.Som.acorde();
    }
  }
  const CSS = `.roda-svg{width:100%;height:auto;display:block}
  .roda-svg .r-pt{cursor:pointer}.roda-svg .r-pt:hover g,.roda-svg .r-pt.sel g{filter:url(#rg-brilho)}
  .roda-svg .r-setor{cursor:pointer;transition:fill-opacity .2s}.roda-svg .r-setor:hover{fill-opacity:.34}
  .roda-svg .r-asp{transition:stroke-opacity .2s,stroke-width .2s}.roda-svg.foco-asp .r-asp{stroke-opacity:.08}.roda-svg.foco-asp .r-asp.on{stroke-opacity:1;stroke-width:3}
  .r-oculto{opacity:0}
  .r-surge{animation:rSurge .45s ease-out both}
  .r-destaque{animation:rDestaque .9s ease-out both}
  .r-desenha{stroke-dasharray:1;animation:rDesenha .7s ease-out both}
  line.r-asp.r-desenha{stroke-dasharray:none;animation:rSurge .5s ease-out both}
  @keyframes rSurge{from{opacity:0;transform:scale(.6);transform-origin:center;transform-box:fill-box}to{opacity:1;transform:none}}
  @keyframes rDestaque{0%{opacity:0;transform:scale(2.2);transform-box:fill-box;transform-origin:center}60%{opacity:1;transform:scale(1.25)}100%{opacity:1;transform:none}}
  @keyframes rDesenha{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
  @media (prefers-reduced-motion:reduce){.r-surge,.r-destaque,.r-desenha{animation:none}}`;
  const st = document.createElement('style'); st.textContent = CSS; (document.head || document.documentElement).appendChild(st);
  window.Roda = { svg, animar, COR_ASP, COR_EL, DASH };
})();
