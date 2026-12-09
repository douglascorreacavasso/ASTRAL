# -*- coding: utf-8 -*-
"""LABORATÓRIO ESOTÉRICO · gerador de QR Code próprio e mínimo (modo bytes, versões 1 a 10, correção L ou M). Claude, 06/12/2026.
Serve para mostrar na tela do PC o endereço do celular. Escrito do zero a partir da especificação pública (ISO/IEC 18004); sem biblioteca de terceiros.
Conferido nos testes decodificando as imagens geradas com o leitor de QR do OpenCV."""

# (códigos de correção por bloco, [(quantos blocos, bytes de dados por bloco), ...]) por versão (índice = versão) e nível
_BLOCOS = {
    "L": [None, (7, [(1, 19)]), (10, [(1, 34)]), (15, [(1, 55)]), (20, [(1, 80)]), (26, [(1, 108)]), (18, [(2, 68)]), (20, [(2, 78)]), (24, [(2, 97)]), (30, [(2, 116)]), (18, [(2, 68), (2, 69)])],
    "M": [None, (10, [(1, 16)]), (16, [(1, 28)]), (26, [(1, 44)]), (18, [(2, 32)]), (24, [(2, 43)]), (16, [(4, 27)]), (18, [(4, 31)]), (22, [(2, 38), (2, 39)]), (22, [(3, 36), (2, 37)]), (26, [(4, 43), (1, 44)])],
}
_ALINHAMENTO = [None, [], [6, 18], [6, 22], [6, 26], [6, 30], [6, 34], [6, 22, 38], [6, 24, 42], [6, 26, 46], [6, 28, 50]]
_NIVEL_BITS = {"L": 1, "M": 0}

_EXP, _LOG = [0] * 512, [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i] = _x
    _LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def _mul(a, b):
    return 0 if a == 0 or b == 0 else _EXP[_LOG[a] + _LOG[b]]


def _gerador(grau):
    g = [1]
    for i in range(grau):
        novo = [0] * (len(g) + 1)
        for j, c in enumerate(g):
            novo[j] ^= c
            novo[j + 1] ^= _mul(c, _EXP[i])
        g = novo
    return g


def _correcao(dados, grau):
    g = _gerador(grau)
    resto = list(dados) + [0] * grau
    for i in range(len(dados)):
        c = resto[i]
        if c:
            for j in range(1, len(g)):
                resto[i + j] ^= _mul(g[j], c)
    return resto[len(dados):]


def _capacidade(versao, nivel):
    ec, grupos = _BLOCOS[nivel][versao]
    return sum(n * d for n, d in grupos)


def _escolher_versao(n_bytes, nivel):
    for v in range(1, 11):
        bits_contagem = 8 if v <= 9 else 16
        if 4 + bits_contagem + 8 * n_bytes <= 8 * _capacidade(v, nivel):
            return v
    raise ValueError("Texto grande demais para este QR (máximo da versão 10).")


def _palavras_de_dados(dados, versao, nivel):
    bits = []

    def poe(valor, n):
        for i in range(n - 1, -1, -1):
            bits.append((valor >> i) & 1)
    poe(0b0100, 4)
    poe(len(dados), 8 if versao <= 9 else 16)
    for b in dados:
        poe(b, 8)
    total = 8 * _capacidade(versao, nivel)
    poe(0, min(4, total - len(bits)))
    while len(bits) % 8:
        bits.append(0)
    palavras = [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]
    pad = 0
    while len(palavras) < total // 8:
        palavras.append(0xEC if pad % 2 == 0 else 0x11)
        pad += 1
    return palavras


def _intercalar(palavras, versao, nivel):
    ec, grupos = _BLOCOS[nivel][versao]
    blocos, pos = [], 0
    for n, d in grupos:
        for _ in range(n):
            blocos.append(palavras[pos:pos + d])
            pos += d
    corr = [_correcao(b, ec) for b in blocos]
    saida = []
    for i in range(max(len(b) for b in blocos)):
        for b in blocos:
            if i < len(b):
                saida.append(b[i])
    for i in range(ec):
        for c in corr:
            saida.append(c[i])
    return saida


class _Matriz:
    def __init__(self, versao):
        self.v = versao
        self.n = 17 + 4 * versao
        self.m = [[False] * self.n for _ in range(self.n)]
        self.f = [[False] * self.n for _ in range(self.n)]       # módulos de função (não recebem dados nem máscara)

    def poe(self, x, y, escuro, funcao=True):
        self.m[y][x] = bool(escuro)
        if funcao:
            self.f[y][x] = True

    def padroes(self):
        n = self.n
        for i in range(n):
            self.poe(6, i, i % 2 == 0)
            self.poe(i, 6, i % 2 == 0)
        for cx, cy in ((3, 3), (n - 4, 3), (3, n - 4)):
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    x, y = cx + dx, cy + dy
                    if 0 <= x < n and 0 <= y < n:
                        self.poe(x, y, max(abs(dx), abs(dy)) not in (2, 4))
        pos = _ALINHAMENTO[self.v]
        for i, cy in enumerate(pos):
            for j, cx in enumerate(pos):
                if (i == 0 and j == 0) or (i == 0 and j == len(pos) - 1) or (i == len(pos) - 1 and j == 0):
                    continue
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        self.poe(cx + dx, cy + dy, max(abs(dx), abs(dy)) != 1)
        self.formato(0, "L")                                       # reserva as áreas (reescrito depois com a máscara certa)
        if self.v >= 7:
            resto = self.v
            for _ in range(12):
                resto = (resto << 1) ^ ((resto >> 11) * 0x1F25)
            bits = (self.v << 12) | resto
            for i in range(18):
                b = (bits >> i) & 1
                a, c = n - 11 + i % 3, i // 3
                self.poe(a, c, b)
                self.poe(c, a, b)

    def formato(self, mascara, nivel):
        n = self.n
        dado = (_NIVEL_BITS[nivel] << 3) | mascara
        resto = dado
        for _ in range(10):
            resto = (resto << 1) ^ ((resto >> 9) * 0x537)
        bits = ((dado << 10) | resto) ^ 0x5412
        b = lambda i: (bits >> i) & 1
        for i in range(6):
            self.poe(8, i, b(i))
        self.poe(8, 7, b(6))
        self.poe(8, 8, b(7))
        self.poe(7, 8, b(8))
        for i in range(9, 15):
            self.poe(14 - i, 8, b(i))
        for i in range(8):
            self.poe(n - 1 - i, 8, b(i))
        for i in range(8, 15):
            self.poe(8, n - 15 + i, b(i))
        self.poe(8, n - 8, True)

    def dados(self, bytes_):
        n, i, direita = self.n, 0, self.n - 1
        while direita >= 1:
            if direita == 6:
                direita = 5
            for vert in range(n):
                for j in range(2):
                    x = direita - j
                    y = n - 1 - vert if ((direita + 1) & 2) == 0 else vert
                    if not self.f[y][x] and i < len(bytes_) * 8:
                        self.m[y][x] = bool((bytes_[i >> 3] >> (7 - (i & 7))) & 1)
                        i += 1
            direita -= 2

    def mascara(self, k):
        regras = [lambda x, y: (x + y) % 2 == 0, lambda x, y: y % 2 == 0, lambda x, y: x % 3 == 0, lambda x, y: (x + y) % 3 == 0,
                  lambda x, y: (x // 3 + y // 2) % 2 == 0, lambda x, y: x * y % 2 + x * y % 3 == 0,
                  lambda x, y: (x * y % 2 + x * y % 3) % 2 == 0, lambda x, y: ((x + y) % 2 + x * y % 3) % 2 == 0]
        r = regras[k]
        for y in range(self.n):
            for x in range(self.n):
                if not self.f[y][x] and r(x, y):
                    self.m[y][x] = not self.m[y][x]

    def penalidade(self):
        n, m, p = self.n, self.m, 0
        linhas = m + [list(c) for c in zip(*m)]
        for l in linhas:
            corrida = 1
            for i in range(1, n):
                if l[i] == l[i - 1]:
                    corrida += 1
                else:
                    if corrida >= 5:
                        p += 3 + corrida - 5
                    corrida = 1
            if corrida >= 5:
                p += 3 + corrida - 5
            s = "".join("1" if c else "0" for c in l)
            p += 40 * (s.count("10111010000") + s.count("00001011101"))
        for y in range(n - 1):
            for x in range(n - 1):
                if m[y][x] == m[y][x + 1] == m[y + 1][x] == m[y + 1][x + 1]:
                    p += 3
        escuros = sum(sum(l) for l in m)
        k = -(-abs(escuros * 20 - n * n * 10) // (n * n)) - 1
        return p + max(0, k) * 10


def gerar(texto, nivel="L"):
    """devolve a matriz do QR como lista de listas de bool (True = módulo escuro), sem a margem."""
    if nivel not in _BLOCOS:
        raise ValueError("nível L ou M")
    dados = texto.encode("utf-8")
    v = _escolher_versao(len(dados), nivel)
    final = _intercalar(_palavras_de_dados(dados, v, nivel), v, nivel)
    melhor = None
    for k in range(8):
        q = _Matriz(v)
        q.padroes()
        q.dados(final)
        q.mascara(k)
        q.formato(k, nivel)
        pen = q.penalidade()
        if melhor is None or pen < melhor[0]:
            melhor = (pen, q.m)
    return melhor[1]


def svg(texto, nivel="L", modulo=6, margem=4):
    """QR em SVG (preto sobre branco, com a margem de 4 módulos que a norma pede)."""
    m = gerar(texto, nivel)
    n = len(m)
    lado = (n + 2 * margem) * modulo
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lado} {lado}" width="{lado}" height="{lado}" shape-rendering="crispEdges"><rect width="{lado}" height="{lado}" fill="#fff"/>']
    d = []
    for y, linha in enumerate(m):
        x = 0
        while x < n:
            if linha[x]:
                x0 = x
                while x < n and linha[x]:
                    x += 1
                d.append(f"M{(x0 + margem) * modulo} {(y + margem) * modulo}h{(x - x0) * modulo}v{modulo}h-{(x - x0) * modulo}z")
            else:
                x += 1
    partes.append(f'<path d="{"".join(d)}" fill="#000"/></svg>')
    return "".join(partes)
