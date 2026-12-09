# -*- coding: utf-8 -*-
"""ASTRAL · biblioteca de textos. Escrita por Claude em 18/11/2026 (infraestrutura), com palavras próprias:
nenhum texto de site foi copiado. Isto é conteúdo de reflexão (astrologia não é ciência exata). Cada frase tem um id
estável (ex.: 'pos:cancer:3') para o aprendizado em grafo dar peso a ela pelo retorno do doug."""

# (nome, [10 positivos], [8 negativos], [7 desafios], 3 palavras, essência, força, lado desafiador, conselho, pedra, significado da pedra, frase da pedra)
S = {}

S[0] = dict(
    nome="Áries", reg="Marte", pal=["Corajoso", "Direto", "Pioneiro"], ess="age primeiro e pensa no caminho andando",
    pos=["Coragem para começar", "Iniciativa que move os outros", "Franqueza que poupa tempo", "Energia para recomeçar", "Espírito competitivo saudável",
         "Entusiasmo contagiante", "Decisão rápida em crise", "Lealdade a quem escolhe", "Honestidade sem rodeios", "Vontade de abrir caminho"],
    neg=["Impaciência com o ritmo alheio", "Explosões que passam rápido, mas ferem", "Dificuldade de ouvir até o fim", "Começa muito e termina pouco",
         "Teimosia disfarçada de convicção", "Pouca tolerância a regras", "Ciúme da própria liberdade", "Cobra rapidez de todos"],
    des=["Esperar sem se angustiar", "Transformar impulso em plano", "Pedir ajuda sem sentir fraqueza", "Terminar o que começa",
         "Lidar com a raiva no instante", "Aceitar que perder faz parte", "Escutar antes de decidir"],
    forca="Sua força é o primeiro passo: quando todos hesitam, você vai. Isso abre portas que os cautelosos nem veem.",
    lado="Você pode atropelar quem está ao lado e depois se cobrar por isso. A pressa é seu ponto cego.",
    conselho="Antes de agir, respire três vezes e pergunte: isto é urgente ou só intenso? Sua energia rende mais com direção.",
    pedra="Diamante", sig="Força, clareza e proteção", fr="Conecte-se com a sua coragem e com a sua clareza.")
S[1] = dict(
    nome="Touro", reg="Vênus", pal=["Constante", "Sensorial", "Leal"], ess="constrói devagar e sustenta o que construiu",
    pos=["Paciência que vence o tempo", "Lealdade firme", "Senso prático afiado", "Gosto pelas coisas bem-feitas", "Calma que acalma os outros",
         "Persistência até o fim", "Generosidade com quem ama", "Faro para segurança e dinheiro", "Afeto que se mostra em gestos", "Capacidade de aproveitar a vida"],
    neg=["Resistência a mudar de ideia", "Apego a coisas e a pessoas", "Teimosia que trava o diálogo", "Preguiça quando está desmotivado",
         "Ciúme possessivo", "Guarda rancor por muito tempo", "Conforto demais vira acomodação", "Desconfia de tudo que é novo"],
    des=["Largar o que já não serve", "Aceitar mudanças que não escolheu", "Separar valor pessoal de bens", "Falar do que sente em vez de calar",
         "Flexibilizar a rotina", "Não transformar segurança em prisão", "Perdoar sem esperar que o outro mude"],
    forca="Você sustenta. Onde há prazo longo, esforço repetido e lealdade, você chega e fica, e isso vale mais que brilho.",
    lado="Quando se sente ameaçado, vira pedra: não cede, não explica e não escuta. A calma vira muro.",
    conselho="Escolha uma mudança pequena por mês e faça de propósito. Você é forte o bastante para se mexer sem perder a base.",
    pedra="Esmeralda", sig="Estabilidade, abundância e cura do coração", fr="Conecte-se com a sua calma e com o que você constrói.")
S[2] = dict(
    nome="Gêmeos", reg="Mercúrio", pal=["Curioso", "Ágil", "Comunicativo"], ess="aprende conversando e entende conectando ideias",
    pos=["Curiosidade que não envelhece", "Facilidade para se comunicar", "Rapidez de raciocínio", "Humor leve", "Adaptação a qualquer grupo",
         "Versatilidade nos talentos", "Boa memória para detalhes", "Sabe explicar coisas difíceis", "Vontade de aprender", "Gosta de ligar pessoas e ideias"],
    neg=["Dispersão entre muitas coisas", "Inconstância nas decisões", "Fala demais quando está nervoso", "Superficialidade quando se cansa",
         "Evita conversas profundas e pesadas", "Muda de opinião para agradar", "Ansiedade mental sem pausa", "Promete mais do que cumpre"],
    des=["Ficar com uma coisa até o fim", "Silenciar a mente para dormir", "Sentir em vez de só analisar", "Ser coerente entre o que diz e faz",
         "Aprofundar vínculos", "Não usar humor para fugir", "Decidir sem querer todas as opções"],
    forca="Sua força é a mente rápida e a palavra solta. Você traduz, conecta e abre conversas onde outros travam.",
    lado="Pode se esconder atrás de piadas e de planos novos para não sentir o que pesa. A leveza vira fuga.",
    conselho="Escreva o que pensa antes de falar o que sente. E escolha um projeto por vez até ele ficar de pé.",
    pedra="Ágata", sig="Equilíbrio, clareza mental e comunicação", fr="Conecte-se com a sua curiosidade e com a sua palavra.")
S[3] = dict(
    nome="Câncer", reg="Lua", pal=["Sensível", "Protetor", "Intuitivo"], ess="sente o clima do ambiente antes de qualquer palavra",
    pos=["Amor incondicional e lealdade", "Intuição apurada", "Sensibilidade e empatia", "Criatividade e imaginação", "Determinação e resiliência",
         "Capacidade de se reinventar", "Espírito de família e amizade", "Humor único e jeito divertido", "Coragem para ser quem você é",
         "Conexão forte com o amor e a arte"],
    neg=["Se preocupa demais e sente tudo muito intensamente", "Pode guardar mágoas e se vingar em silêncio", "Às vezes se isola e fecha o coração",
         "Tem ansiedade e pensamentos acelerados", "Pode ser teimoso e impulsivo", "Se cobra demais e nunca se acha suficiente",
         "Tem medo de perder quem ama", "Leva críticas para o lado pessoal"],
    des=["Equilibrar emoção e razão", "Não se sacrificar tanto pelos outros", "Confiar mais em si mesmo", "Controlar a ansiedade",
         "Lidar com ciúmes e possessividade", "Expressar o que sente sem medo", "Aceitar que você também merece ser cuidado"],
    forca="Sua sensibilidade é força: ela é a bússola que lê pessoas e momentos. A imaginação que te move e o seu amor tornam o mundo ao redor mais humano.",
    lado="Você sente tudo e, às vezes, carrega o peso do mundo nas costas. Lembre-se: você também precisa descansar e, ao colocar você em primeiro lugar, você já faz a diferença.",
    conselho="Confie na sua intuição, cuide do seu coração, estabeleça limites e celebre suas conquistas. Não tenha medo de ser quem você é.",
    pedra="Pérola", sig="Sensibilidade, proteção, intuição e amor", fr="Conecte-se com a Lua e com o seu coração.")
S[4] = dict(
    nome="Leão", reg="Sol", pal=["Radiante", "Generoso", "Orgulhoso"], ess="precisa brilhar para dar calor a quem está perto",
    pos=["Generosidade de coração aberto", "Presença que ilumina o ambiente", "Coragem de assumir o centro", "Lealdade a toda prova", "Criatividade expressiva",
         "Capacidade de motivar os outros", "Dignidade nos momentos difíceis", "Alegria contagiante", "Proteção a quem ama", "Orgulho saudável do que faz"],
    neg=["Precisa de reconhecimento constante", "Orgulho ferido demais", "Dramatiza quando se sente ignorado", "Dificuldade de pedir desculpas",
         "Gosta de mandar sem perceber", "Vaidade que esconde insegurança", "Cobra gratidão de quem ajudou", "Gasta além para agradar"],
    des=["Receber crítica sem se ferir", "Dividir o palco", "Admitir o erro em voz alta", "Amar sem plateia",
         "Ouvir a opinião de quem discorda", "Cuidar da insegurança que o orgulho cobre", "Pedir em vez de esperar que adivinhem"],
    forca="Seu calor reúne pessoas. Quando você acredita, os outros acreditam junto, e isso é liderança de verdade.",
    lado="Sem reconhecimento, você murcha e fica duro. O orgulho vira armadura e te isola de quem te ama.",
    conselho="Brilhe, mas deixe espaço para os outros brilharem também. Elogie primeiro: o retorno vem maior.",
    pedra="Rubi", sig="Vitalidade, paixão e proteção do coração", fr="Conecte-se com o seu brilho e com a sua coragem.")
S[5] = dict(
    nome="Virgem", reg="Mercúrio", pal=["Atento", "Prestativo", "Analítico"], ess="melhora o que toca e percebe o detalhe que falta",
    pos=["Olhar atento para detalhes", "Disposição para ajudar", "Organização que dá paz", "Inteligência prática", "Honestidade e discrição",
         "Cuidado com a saúde e o corpo", "Humildade para aprender", "Responsabilidade com o combinado", "Capacidade de resolver problemas", "Modéstia que inspira confiança"],
    neg=["Autocrítica excessiva", "Crítica fácil aos outros", "Preocupação que não desliga", "Perfeccionismo que paralisa",
         "Dificuldade de relaxar", "Controla o que pode e o que não pode", "Reclama em vez de pedir", "Ansiedade que vai para o corpo"],
    des=["Aceitar o 'bom o bastante'", "Parar de se comparar", "Receber ajuda sem sentir dívida", "Confiar no processo",
         "Reconhecer o próprio valor", "Descansar sem culpa", "Deixar a bagunça existir de vez em quando"],
    forca="Sua força é o cuidado concreto. Você faz a vida funcionar, e o que você organiza dura.",
    lado="A mesma lente que acha o erro te acusa o tempo todo. Você é mais duro consigo do que com qualquer outra pessoa.",
    conselho="Para cada defeito que apontar em si, escreva uma qualidade. Seu valor não depende de estar sempre útil.",
    pedra="Safira", sig="Foco, discernimento e serenidade", fr="Conecte-se com o seu cuidado e com a sua clareza.")
S[6] = dict(
    nome="Libra", reg="Vênus", pal=["Harmônico", "Gentil", "Justo"], ess="busca equilíbrio e enxerga os dois lados de tudo",
    pos=["Diplomacia natural", "Senso de justiça", "Gosto pela beleza", "Charme e gentileza", "Capacidade de ouvir os dois lados",
         "Talento para parcerias", "Gentileza que desarma conflitos", "Sensibilidade estética", "Cooperação com o grupo", "Busca de paz em casa e no trabalho"],
    neg=["Indecisão que cansa os outros", "Evita conflito até explodir por dentro", "Depende da aprovação alheia", "Cede para manter a paz e se ressente depois",
         "Superficialidade para agradar", "Dificuldade de ficar sozinho", "Adia o que é desconfortável", "Idealiza a relação"],
    des=["Decidir sem consultar todo mundo", "Dizer não com carinho", "Ficar bem sozinho", "Enfrentar conflito necessário",
         "Separar o que quer do que esperam", "Não buscar equilíbrio à custa de si", "Aceitar que a harmonia às vezes pede conversa difícil"],
    forca="Sua força é criar pontes. Onde há briga, você acha o meio; onde há feiura, você acha o jeito de ficar belo.",
    lado="O medo de desagradar te faz concordar com tudo e sumir dentro das próprias relações.",
    conselho="Pratique decisões pequenas sozinho e sem consultar ninguém. Paz de verdade inclui o seu 'não'.",
    pedra="Opala", sig="Equilíbrio emocional, beleza e inspiração", fr="Conecte-se com a sua harmonia e com o seu senso de justiça.")
S[7] = dict(
    nome="Escorpião", reg="Plutão", pal=["Intenso", "Profundo", "Resiliente"], ess="vai fundo em tudo e não se contenta com a superfície",
    pos=["Intensidade verdadeira", "Capacidade de se transformar", "Lealdade profunda", "Intuição para o que está oculto", "Resiliência diante de perdas",
         "Foco total quando se decide", "Coragem para encarar a verdade", "Sensualidade e magnetismo", "Defende com unhas e dentes quem escolheu", "Capacidade de guardar segredos"],
    neg=["Desconfiança fácil", "Ciúme e possessividade", "Guarda mágoa por anos", "Tudo ou nada nas relações",
         "Controla para não se sentir vulnerável", "Silêncio que pune", "Dificuldade de perdoar", "Mergulha em pensamentos sombrios"],
    des=["Confiar sem testar", "Soltar o controle", "Perdoar de verdade", "Mostrar vulnerabilidade",
         "Lidar com ciúme e possessividade", "Não usar o silêncio como arma", "Aceitar o meio-termo"],
    forca="Você atravessa o que quebra os outros e volta mais inteiro. Sua profundidade enxerga o que ninguém diz.",
    lado="Quando se sente ferido, você se fecha e ataca por dentro. A intensidade pode virar controle.",
    conselho="Mostre a sua vulnerabilidade a poucas pessoas de confiança. Ser visto por inteiro é o que você mais procura.",
    pedra="Topázio", sig="Transformação, coragem e proteção emocional", fr="Conecte-se com a sua profundidade e com a sua renovação.")
S[8] = dict(
    nome="Sagitário", reg="Júpiter", pal=["Otimista", "Livre", "Aventureiro"], ess="busca sentido e horizonte maior em tudo que faz",
    pos=["Otimismo que levanta o grupo", "Amor pela liberdade", "Curiosidade por culturas e ideias", "Honestidade franca", "Senso de humor expansivo",
         "Coragem para arriscar", "Generosidade com o que sabe", "Fé no futuro", "Gosto por aprender e ensinar", "Espírito aventureiro"],
    neg=["Fala sem medir o impacto", "Promete mais do que entrega", "Foge de compromissos que prendem", "Impaciência com detalhes",
         "Exagera em promessas e gastos", "Acha que tem sempre razão", "Perde o interesse rápido", "Evita assuntos pesados"],
    des=["Ficar quando dá vontade de ir", "Cuidar dos detalhes", "Escutar sem dar lição", "Cumprir o que promete",
         "Aceitar limites", "Não fugir pelo caminho da graça", "Aprofundar em vez de só expandir"],
    forca="Sua fé no próximo passo é contagiante. Você enxerga possibilidade onde os outros enxergam fim de linha.",
    lado="A liberdade pode virar fuga: você parte antes que a relação ou o projeto peça profundidade.",
    conselho="Escolha uma raiz (um lugar, uma pessoa, um estudo) e mergulhe nela. A aventura maior está no que se aprofunda.",
    pedra="Turquesa", sig="Proteção em viagens, verdade e expansão", fr="Conecte-se com a sua liberdade e com o seu horizonte.")
S[9] = dict(
    nome="Capricórnio", reg="Saturno", pal=["Disciplinado", "Ambicioso", "Confiável"], ess="constrói com disciplina e planeja para a longa distância",
    pos=["Disciplina que sustenta metas", "Responsabilidade com o que assume", "Paciência para o longo prazo", "Ambição saudável", "Senso de dever",
         "Maturidade desde cedo", "Capacidade de organizar recursos", "Humor seco e inteligente", "Lealdade discreta", "Resistência nos momentos difíceis"],
    neg=["Cobra demais de si e dos outros", "Não sabe parar nem nas férias", "Frieza aparente", "Medo de falhar que trava",
         "Trabalha demais e esquece de viver", "Pessimismo antes de tentar", "Guarda emoções por orgulho", "Mede o valor pelo resultado"],
    des=["Tirar folga sem sentir que perdeu tempo", "Mostrar afeto em palavras", "Aceitar ajuda", "Acreditar no resultado antes de ver",
         "Separar valor pessoal de produtividade", "Viver o presente", "Permitir-se brincar"],
    forca="Você chega onde se propõe. A disciplina que parece dura é o que torna seus sonhos possíveis.",
    lado="A exigência vira peso: você se trata como um projeto e esquece que também é uma pessoa.",
    conselho="Agende descanso como agenda reunião. Quem cuida da obra precisa cuidar do construtor.",
    pedra="Granada", sig="Persistência, proteção e energia vital", fr="Conecte-se com a sua disciplina e com a sua constância.")
S[10] = dict(
    nome="Aquário", reg="Urano", pal=["Original", "Independente", "Visionário"], ess="pensa à frente do tempo e valoriza a própria liberdade",
    pos=["Originalidade que quebra padrões", "Mente aberta", "Independência", "Senso de coletivo", "Inteligência inventiva",
         "Amizade leal e livre", "Visão de futuro", "Tolerância com as diferenças", "Capacidade de ver de fora", "Ideais que movem causas"],
    neg=["Distância emocional quando se sente pressionado", "Teimosia nas próprias ideias", "Rebeldia sem causa em certos dias", "Dificuldade de lidar com emoção alheia",
         "Imprevisibilidade que cansa quem ama", "Frieza ao analisar demais", "Se acha diferente demais para pedir ajuda", "Foge de rotina e compromisso"],
    des=["Mostrar o que sente", "Criar intimidade sem perder liberdade", "Aceitar rotina como aliada", "Ouvir quem pensa diferente",
         "Deixar as pessoas chegarem perto", "Pedir colo e ajuda", "Transformar ideal em ação"],
    forca="Você vê o que ainda não existe e tem coragem de ser diferente. Isso abre caminhos para outras pessoas.",
    lado="A necessidade de espaço pode virar frieza: você se retira em vez de dizer que está magoado.",
    conselho="Diga em voz alta o que sente, mesmo em frases curtas. Liberdade e intimidade podem existir juntas.",
    pedra="Ametista", sig="Intuição, serenidade e proteção mental", fr="Conecte-se com a sua originalidade e com o seu futuro.")
S[11] = dict(
    nome="Peixes", reg="Netuno", pal=["Sonhador", "Compassivo", "Artístico"], ess="sente com o mundo todo e traduz em imaginação",
    pos=["Compaixão profunda", "Imaginação rica", "Intuição que acerta", "Sensibilidade artística", "Generosidade sem medida",
         "Capacidade de perdoar", "Espiritualidade e fé", "Empatia que acolhe", "Adaptação fluida", "Romantismo e delicadeza"],
    neg=["Absorve a dor dos outros", "Foge da realidade quando dói", "Dificuldade de impor limites", "Se perde em fantasias",
         "Vitimização em dias frágeis", "Procrastina o que pesa", "Idealiza pessoas e se decepciona", "Confunde sacrifício com amor"],
    des=["Dizer não sem culpa", "Separar o que é seu do que é do outro", "Encarar a realidade no tempo certo", "Transformar sonho em passo",
         "Não se anular pelo outro", "Cuidar do corpo e da rotina", "Confiar nos próprios limites"],
    forca="Sua empatia cura. Você enxerga a dor escondida e a transforma em arte, cuidado e esperança.",
    lado="Sem limites, você se dissolve nos outros e acaba sem saber onde termina a sua vontade.",
    conselho="Crie rituais simples (água, música, caminhada) para voltar ao seu centro. E treine dizer 'agora não'.",
    pedra="Água-marinha", sig="Calma, coragem e comunicação do coração", fr="Conecte-se com a sua empatia e com os seus sonhos.")

# frases curtas por posição (Lua e Ascendente)
LUA = {
    0: "precisa agir para se sentir seguro e reage rápido ao que sente",
    1: "busca conforto, rotina e contato físico para se acalmar",
    2: "processa emoções conversando, escrevendo e se distraindo com ideias",
    3: "sente tudo fundo, cuida de quem ama e precisa de um lar emocional",
    4: "precisa se sentir reconhecido e amado com calor para se abrir",
    5: "acalma-se organizando, ajudando e resolvendo problemas práticos",
    6: "se equilibra em companhia e sofre com brigas e frieza",
    7: "sente com intensidade total e guarda muita coisa por dentro",
    8: "se refaz em movimento, humor e sentido para a vida",
    9: "controla a emoção, mostra pouco e valoriza segurança e respeito",
    10: "precisa de espaço e de ideias para entender o que sente",
    11: "absorve o ambiente como esponja e se acalma na arte e na solidão",
}
ASC = {
    0: "chega direto e com energia, e passa a imagem de quem decide rápido",
    1: "parece calmo, firme e confiável logo no primeiro contato",
    2: "é visto como simpático, curioso e cheio de assunto",
    3: "mostra um lado acolhedor e protetor, mas se abre devagar",
    4: "tem presença marcante e atrai olhares sem esforço",
    5: "passa uma imagem discreta, cuidadosa e atenta",
    6: "tem jeito gentil, elegante e conciliador",
    7: "passa magnetismo e mistério, e observa antes de falar",
    8: "parece animado, aberto e sempre pronto para o próximo passo",
    9: "é visto como sério, responsável e mais maduro que a idade",
    10: "passa uma imagem original e um pouco distante",
    11: "parece suave, sonhador e difícil de definir",
}

PLANETA_TEMA = {
    "sol": "identidade e vitalidade", "lua": "emoções e necessidades", "mer": "mente e comunicação", "ven": "afeto e valores",
    "mar": "ação e desejo", "jup": "crescimento e sorte", "sat": "limites e maturidade", "ura": "mudança e liberdade",
    "net": "sonho e sensibilidade", "plu": "transformação e poder", "nod": "direção de vida", "lil": "sombra e desejo de independência",
    "asc": "como você chega ao mundo", "mc": "vocação e imagem pública"}
ESTILO_SIGNO = ["com impulso", "com firmeza e calma", "com curiosidade", "com sensibilidade", "com calor e orgulho", "com cuidado e análise",
                "com equilíbrio e charme", "com intensidade", "com otimismo e liberdade", "com disciplina", "com originalidade", "com empatia e imaginação"]
CASA_TEMA = {1: "a própria pessoa", 2: "dinheiro e valores", 3: "comunicação e irmãos", 4: "casa e família", 5: "criatividade e amor",
             6: "rotina e saúde", 7: "parcerias e casamento", 8: "crises e intimidade", 9: "estudos e viagens", 10: "carreira",
             11: "amigos e projetos", 12: "mundo interno e descanso"}

ASPECTO_TXT = {
    "conj": "se fundem: os dois temas funcionam como um só, forte e difícil de separar",
    "opos": "puxam em direções opostas: pedem equilíbrio e escolha consciente",
    "quad": "geram atrito produtivo: pedem esforço e ação para destravar",
    "trig": "fluem com facilidade: é um talento que costuma vir sem esforço",
    "sext": "cooperam quando há iniciativa: uma oportunidade que pede ação",
    "quin": "pedem ajuste constante: dois temas que precisam aprender a se entender",
}
ASPECTO_TOM = {"conj": 0, "opos": -1, "quad": -1, "trig": 1, "sext": 1, "quin": -0.3}

ELEMENTO_TXT = {
    "fogo": "movimento, coragem e entusiasmo", "terra": "praticidade, constância e corpo", "ar": "ideias, conversa e distância para pensar",
    "água": "sentimento, intuição e vínculo"}
MODO_TXT = {"cardinal": "começa e inicia", "fixo": "sustenta e persiste", "mutável": "adapta e muda de forma"}

SANGUE = {
    "A": ["Cuidadoso", "Organizado", "Sensível"], "B": ["Criativo", "Independente", "Curioso"],
    "AB": ["Racional", "Reservado", "Versátil"], "O": ["Confiante", "Determinado", "Sociável"]}
SANGUE_NOTA = "Tipo sanguíneo na personalidade é uma tradição popular (principalmente japonesa), sem base científica. Entra só se a pessoa informar."

NUM = {1: "iniciativa e independência", 2: "cooperação e sensibilidade", 3: "expressão e criatividade", 4: "ordem e construção",
       5: "mudança e liberdade", 6: "cuidado e responsabilidade", 7: "estudo e silêncio", 8: "poder e realização",
       9: "ideal e encerramento", 11: "intuição elevada (número mestre)", 22: "construção em grande escala (número mestre)", 33: "serviço amoroso (número mestre)"}

AREAS = ["Amor", "Trabalho", "Dinheiro", "Saúde e energia", "Comunicação", "Família"]
# pesos por planeta em cada área (para o dia e para o casal)
AREA_PLANETAS = {
    "Amor": {"ven": 1.0, "lua": 0.8, "mar": 0.6, "sol": 0.4},
    "Trabalho": {"sat": 1.0, "sol": 0.8, "mar": 0.7, "jup": 0.6, "mc": 1.0},
    "Dinheiro": {"jup": 1.0, "ven": 0.9, "sat": 0.6, "plu": 0.4},
    "Saúde e energia": {"mar": 1.0, "sol": 0.9, "lua": 0.6, "sat": 0.5},
    "Comunicação": {"mer": 1.0, "ura": 0.4, "lua": 0.4, "jup": 0.4},
    "Família": {"lua": 1.0, "sat": 0.6, "ven": 0.5, "sol": 0.4},
}
CONSELHO_AREA = {
    "Amor": ("Conversa sincera rende; evite cobrar resposta na hora.", "Cuide do tom: o que for dito hoje fica marcado."),
    "Trabalho": ("Bom momento para apresentar ideias e fechar tarefas.", "Adie decisões grandes e revise tudo duas vezes."),
    "Dinheiro": ("Organize contas e negocie com calma.", "Evite compra por impulso e assinar sem ler."),
    "Saúde e energia": ("Energia boa: aproveite para se mexer e dormir bem.", "Poupe o corpo e não carregue peso demais."),
    "Comunicação": ("Escreva, ligue e esclareça pendências.", "Releia antes de enviar e escute até o fim."),
    "Família": ("Bom dia para visitar, ligar e resolver pendência afetiva.", "Evite assuntos antigos à mesa e segure a irritação."),
}

FASES_LUA = [(0, "Lua nova", "momento de plantar intenções e começar em silêncio"), (45, "Lua crescente", "momento de agir e construir"),
             (90, "Quarto crescente", "momento de decidir e enfrentar obstáculos"), (135, "Lua gibosa", "momento de ajustar e refinar"),
             (180, "Lua cheia", "momento de colher, ver resultados e sentir mais"), (225, "Lua disseminadora", "momento de compartilhar e ensinar"),
             (270, "Quarto minguante", "momento de soltar o que não funciona"), (315, "Lua balsâmica", "momento de descansar e fechar ciclos")]


def frase_id(chave):
    return chave
