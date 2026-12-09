// ASTRAL · passo a passo com balões (01/12/2026; padrão de todos os programas: E:\PROJETOS\_COMUM\TOUR_GUIADO). Texto curto: "primeiro faça isto, depois isto".
// Passos que dependem de um mapa já calculado têm uma nota para quando ele ainda não existe.
'use strict';
(() => {
  const ir = (nome, extra) => () => aba(nome, extra);
  const SEM_MAPA = 'Esta parte aparece depois que um mapa for calculado (use "Novo mapa" ou "Entrada").';
  const SO_PROF = 'Esta aba existe no modo profissional. Use "Trocar modo" no topo para ver.';
  Tour.registrar({
    nome: 'principal', titulo: 'Passo a passo do ASTRAL', passos: [
      { alvo: '.entrada-cartoes', titulo: 'Primeiro, escolha o modo', texto: 'Ao abrir, o ASTRAL pergunta como você quer usar. A escolha fica lembrada e dá para trocar a qualquer hora.', antes: ir('entrada') },
      { alvo: '.entrada-cartao[data-modo=simples]', titulo: 'Modo simples', texto: 'Faz poucas perguntas, um campo por vez (nome completo, data, hora e cidade), e entrega uma resposta bonita e direta, com o quadro "O que fazer com isto".' },
      { alvo: '.entrada-cartao[data-modo=profissional]', titulo: 'Modo profissional', texto: 'Pede os mesmos quatro dados e, depois, deixa preencher campos opcionais (apelido, confiança na hora, coordenadas…). A resposta traz todos os dados do mapa.' },
      { alvo: '#abas', titulo: 'As abas', texto: 'Cada aba é uma tela. No modo simples aparecem poucas (Novo mapa, Meu mapa, Perguntar ao céu, Aulas, Exercícios, Ajuda); no profissional, todas.' },
      { alvo: 'button[data-acao=trocar_modo]', titulo: 'Trocar de modo', texto: 'Este botão do topo volta à primeira tela, para escolher simples ou profissional de novo.' },
      { alvo: '#conteudo .essenciais', titulo: 'Depois de calcular: o essencial', texto: 'Sol, Lua, Ascendente e pedra ficam em destaque. Abaixo, o quadro "O que fazer com isto" e o mapa no estilo escolhido.', antes: ir('resultado'), semAlvo: SEM_MAPA },
      { alvo: '.chips-estilo.escopo', titulo: 'Meu mapa, um dia ou nós dois', texto: 'Troque aqui entre o seu mapa, um dia específico (escolha a data e a hora) e o mapa de duas pessoas (a outra pessoa precisa saber e concordar).', semAlvo: SEM_MAPA },
      { alvo: '.chips-estilo:not(.escopo)', titulo: 'Estilos de exibição', texto: 'Cartão, Resumo, Stories, Roda, Frase, WhatsApp, Linha do tempo, Calendário e Folha A4: os mesmos dados, em outra forma.', semAlvo: SEM_MAPA },
      { alvo: '#conteudo svg', titulo: 'A roda do mapa', texto: 'Planetas, signos e casas. Ligue "Nomes" (tecla N) para ler os nomes ao lado dos símbolos.', antes: ir('mapa'), semAlvo: SEM_MAPA },
      { alvo: '#abas [data-aba=aspectos]', titulo: 'Aspectos', texto: 'A matriz mostra o ângulo entre cada par de pontos do mapa e a folga (orbe) de cada um.', semAlvo: SO_PROF },
      { alvo: '#abas [data-aba=leitura]', titulo: 'Leitura', texto: 'O texto do mapa por tema. Em cada frase, "faz sentido" ou "não" ensina o programa qual vem primeiro.', semAlvo: SO_PROF },
      { alvo: '#conteudo form', titulo: 'Perguntar ao céu: dia e hora', texto: 'Escreva a pergunta do seu jeito ("quando conheço alguém novo?", "melhor dia para investir?", "devo viajar dia 20?") ou toque num exemplo. A resposta traz datas, o motivo em palavras simples, o diagrama do dia (verde bom, cinza neutro, vermelho delicado) e o que fazer em cada faixa de horário. Quem já tem um compromisso marcado usa o formulário recolhido logo abaixo.', antes: ir('dia_hora'), semAlvo: SEM_MAPA },
      { alvo: '#abas [data-aba=aulas]', titulo: 'Aulas', texto: 'Contas passo a passo (hora, Sol, signo, casas, aspectos, trânsitos…) com teste de 3 perguntas e técnicas de concentração.', antes: ir('aulas'), semAlvo: SEM_MAPA },
      { alvo: '#abas [data-aba=exercicios]', titulo: 'Exercícios', texto: 'Perguntas por assunto, com revisão do que você erra e placar contra o acaso de 25%.', semAlvo: SEM_MAPA },
      { alvo: '.tools button[data-aba=config]', titulo: 'Exportar', texto: 'Gera o mapa em vários formatos (cartão, PDF, WhatsApp, calendário…) nos três modos, numa pasta de saída.' },
      { alvo: '#bt-nomes', titulo: 'Nomes ao lado dos glifos', texto: 'Liga e desliga os nomes dos planetas e signos na roda. A tecla N faz o mesmo.' },
      { alvo: '.tools button[data-aba=ajuda]', titulo: 'Quando precisar de ajuda', texto: 'F1 abre a Ajuda, com os balões numerados, o glossário, os atalhos e o botão para abrir o manual em documento. Este passo a passo pode ser repetido quando quiser.' },
    ],
  });
  document.addEventListener('click', ev => {
    const b = ev.target.closest('[data-tour]'); if (b) Tour.iniciar(b.dataset.tour);
    const m = ev.target.closest('[data-manual]');
    if (m) acao('abrir_manual').then(() => aviso('Manual aberto.', 'ok')).catch(e => aviso(e.message, 'erro'));
  });
})();
