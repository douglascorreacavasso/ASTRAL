// ASTRAL V2 · vocabulário de interpretação (Claude, 02/12/2026). As frases são MONTADAS a partir do mapa calculado
// (planeta + signo + casa + aspecto); não há leitura pronta por pessoa. Base: astrologia ocidental tradicional/moderna
// (significados clássicos dos planetas, signos e casas). É ferramenta de reflexão, não ciência exata.
'use strict';
(() => {
  const PL = {
    sol: { tema: 'identidade, vitalidade e propósito', leigo: 'quem você é no fundo e o que te dá energia', verbo: 'brilhar' },
    lua: { tema: 'emoções, necessidades e memória afetiva', leigo: 'como você sente, o que te acalma e te dá segurança', verbo: 'sentir' },
    mer: { tema: 'mente, fala, estudo e negócios do dia a dia', leigo: 'como você pensa, aprende e conversa', verbo: 'pensar' },
    ven: { tema: 'amor, prazer, beleza, valores e dinheiro', leigo: 'como você ama, o que acha bonito e como lida com dinheiro', verbo: 'amar' },
    mar: { tema: 'ação, desejo, coragem e conflito', leigo: 'como você age, briga e corre atrás do que quer', verbo: 'agir' },
    jup: { tema: 'expansão, sorte, fé e crescimento', leigo: 'onde a vida tende a abrir portas e você cresce', verbo: 'expandir' },
    sat: { tema: 'estrutura, limite, disciplina e maturidade', leigo: 'onde a vida cobra esforço e, com o tempo, dá solidez', verbo: 'construir' },
    ura: { tema: 'mudança súbita, liberdade e originalidade', leigo: 'onde você quer ser livre e diferente', verbo: 'libertar' },
    net: { tema: 'sonho, intuição, espiritualidade e confusão', leigo: 'onde você sonha, se inspira e às vezes se ilude', verbo: 'sonhar' },
    plu: { tema: 'poder, crise e transformação profunda', leigo: 'onde você passa por mudanças profundas e renasce', verbo: 'transformar' },
    nod: { tema: 'direção de crescimento (para onde a vida puxa)', leigo: 'o caminho que faz você crescer nesta vida', verbo: 'crescer' },
    lil: { tema: 'desejo reprimido, recusa e autonomia', leigo: 'o que você não aceita negociar', verbo: 'recusar' },
    asc: { tema: 'jeito de chegar, corpo e primeira impressão', leigo: 'como as pessoas te veem de cara', verbo: 'aparecer' },
    mc: { tema: 'carreira, reputação e direção pública', leigo: 'o que você busca na carreira e como é visto no mundo', verbo: 'realizar' },
  };
  const SG = [
    { q: 'iniciativa, coragem, pressa e franqueza', l: 'corajoso, direto e rápido para começar', s: 'impaciência', prof: 'empreender, esportes, emergência, liderança de projetos novos' },
    { q: 'estabilidade, sensualidade, paciência e senso prático', l: 'calmo, persistente e ligado ao conforto', s: 'teimosia', prof: 'finanças, gastronomia, design, agro, artes manuais' },
    { q: 'curiosidade, versatilidade, comunicação e troca', l: 'curioso, falante e cheio de ideias', s: 'dispersão', prof: 'comunicação, ensino, vendas, escrita, tecnologia' },
    { q: 'cuidado, memória, proteção e sensibilidade', l: 'acolhedor, sensível e protetor', s: 'mágoa guardada', prof: 'saúde, cuidado, alimentação, imóveis, psicologia' },
    { q: 'expressão, orgulho, generosidade e criatividade', l: 'caloroso, criativo e gosta de brilhar', s: 'vaidade', prof: 'artes, palco, liderança, educação infantil, marketing' },
    { q: 'análise, método, serviço e aperfeiçoamento', l: 'organizado, detalhista e prestativo', s: 'crítica excessiva', prof: 'saúde, análise de dados, revisão, logística, programação' },
    { q: 'equilíbrio, diplomacia, estética e parceria', l: 'gentil, justo e bom de convivência', s: 'indecisão', prof: 'direito, moda, design, mediação, relações públicas' },
    { q: 'intensidade, profundidade, estratégia e entrega', l: 'intenso, leal e investigador', s: 'controle', prof: 'investigação, psicologia, finanças, pesquisa, medicina' },
    { q: 'expansão, fé, aventura e busca de sentido', l: 'otimista, aventureiro e sincero', s: 'exagero', prof: 'viagens, ensino superior, direito, filosofia, comércio exterior' },
    { q: 'ambição, responsabilidade, estrutura e tempo', l: 'responsável, ambicioso e realista', s: 'rigidez', prof: 'gestão, engenharia, administração pública, construção, carreira longa' },
    { q: 'originalidade, ideias coletivas, liberdade e futuro', l: 'original, independente e ligado a grupos', s: 'frieza', prof: 'tecnologia, ciência, inovação, causas sociais, astrologia' },
    { q: 'empatia, imaginação, espiritualidade e entrega', l: 'sensível, intuitivo e sonhador', s: 'fuga da realidade', prof: 'artes, música, terapias, cuidado, espiritualidade, audiovisual' },
  ];
  const CASA = [null,
    { tema: 'identidade, corpo e jeito de começar', leigo: 'você mesmo', area: 'identidade' },
    { tema: 'dinheiro próprio, recursos e autoestima', leigo: 'seu dinheiro', area: 'dinheiro' },
    { tema: 'comunicação, estudos curtos, irmãos e vizinhança', leigo: 'conversas e estudos', area: 'comunicacao' },
    { tema: 'lar, família, raízes e vida íntima', leigo: 'casa e família', area: 'lar' },
    { tema: 'romance, criatividade, filhos e prazer', leigo: 'namoro, filhos e diversão', area: 'criatividade' },
    { tema: 'rotina, trabalho diário, saúde e serviço', leigo: 'rotina, trabalho do dia a dia e saúde', area: 'saude' },
    { tema: 'parcerias, casamento, sócios e o outro', leigo: 'relacionamento sério e sócios', area: 'parcerias' },
    { tema: 'transformação, intimidade, heranças e dinheiro compartilhado', leigo: 'crises, intimidade e dinheiro dividido', area: 'transformacao' },
    { tema: 'viagens, estudos superiores, fé e visão de mundo', leigo: 'viagens, faculdade e fé', area: 'viagens' },
    { tema: 'carreira, reputação e realização pública', leigo: 'carreira e nome', area: 'trabalho' },
    { tema: 'amizades, grupos, redes e projetos futuros', leigo: 'amigos e grupos', area: 'amizades' },
    { tema: 'inconsciente, retiro, espiritualidade e o que está oculto', leigo: 'o lado escondido e o descanso da alma', area: 'inconsciente' },
  ];
  const ASP = {
    conj: { pro: 'fundem as energias (intensifica o tema)', leigo: 'andam juntos, um reforça o outro' },
    opos: { pro: 'polarizam: pedem equilíbrio entre dois lados', leigo: 'puxam para lados opostos; o desafio é equilibrar' },
    trig: { pro: 'fluem com facilidade (talento natural)', leigo: 'combinam bem, sai fácil' },
    quad: { pro: 'geram atrito que obriga a agir', leigo: 'brigam um pouco; isso te empurra a crescer' },
    sext: { pro: 'abrem oportunidade se houver iniciativa', leigo: 'ajudam um ao outro, se você aproveitar' },
    quin: { pro: 'pedem ajustes constantes (desconforto criativo)', leigo: 'não se entendem direito; pede ajuste' },
    ssex: { pro: 'leve atrito de crescimento', leigo: 'um pequeno incômodo que ensina' },
    squa: { pro: 'tensão leve e persistente', leigo: 'um pequeno atrito' },
    sesq: { pro: 'tensão que aparece em momentos de pressão', leigo: 'atrito que surge sob pressão' },
    qnt: { pro: 'talento criativo e habilidade especial', leigo: 'um dom especial' },
  };
  const E = () => window.Efem;
  const sg = i => E().SIGNOS[i][0];
  const nomeP = id => (window.Mapa.NOMES[id] || id);
  function linhaPonto(p, nivel = 'pro') {
    const s = SG[p.signo], pl = PL[p.id] || { tema: '', leigo: '' };
    if (nivel === 'resumo') return `${nomeP(p.id)} em ${sg(p.signo)}: ${pl.leigo} é ${s.l.split(',')[0]}.`;
    if (nivel === 'leigo') return `<b>${nomeP(p.id)} em ${sg(p.signo)}${p.casa && !p.angulo ? `, na área de ${CASA[p.casa].leigo}` : ''}.</b> Isso fala de ${pl.leigo}. Seu jeito aqui é ${s.l}. Cuidado com ${s.s}.`;
    return `<b>${nomeP(p.id)} em ${sg(p.signo)} ${E().fmtGrau(p.lon)}${p.retro ? ' ℞' : ''}${p.angulo ? '' : ` · casa ${p.casa}`}${p.dign ? ` · ${p.dign}` : ''}.</b> ${cap(pl.tema)} expressos com ${s.q}${p.angulo ? '' : `, no campo de ${CASA[p.casa].tema}`}. Sombra: ${s.s}.${p.retro ? ' Retrógrado: energia voltada para dentro, revisão.' : ''}`;
  }
  function linhaAspecto(x, nivel = 'pro') {
    const a = ASP[x.tipo];
    if (nivel === 'leigo') return `${nomeP(x.a)} e ${nomeP(x.b)} ${a.leigo}.`;
    return `${nomeP(x.a)} ${window.Mapa.ASPECTOS.find(q => q.id === x.tipo).nome.toLowerCase()} ${nomeP(x.b)} (orbe ${x.orbe.toFixed(1)}°, ${x.aplicativo ? 'aplicativo' : 'separativo'}): ${a.pro}. ${cap(PL[x.a] ? PL[x.a].tema : '')} × ${PL[x.b] ? PL[x.b].tema : ''}.`;
  }
  const cap = s => s ? s[0].toUpperCase() + s.slice(1) : s;
  window.Textos = { PL, SG, CASA, ASP, linhaPonto, linhaAspecto, cap, sg, nomeP };
})();
