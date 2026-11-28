# -*- coding: utf-8 -*-
"""
Gerador "teletexto glitch" dos pontos turísticos de Natal-RN.
Base 1-bit (pixel de 8px) + blocos de 32px com glifos 8x8, xadrez e caveirinhas,
no mesmo espírito da 01.jpeg.

Uso: python natal_glitch.py [seed]
Saída: pasta ./natal/
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W = 1024          # tamanho final
BASE = 128        # resolução da base 1-bit (pixel = 8px)
TILE = 32         # bloco de glifo
HI = 512          # resolução de desenho das silhuetas

# ---------------------------------------------------------------- paleta
K = (0, 0, 0)
WH = (255, 255, 255)
RED = (235, 10, 10)
DRED = (175, 22, 22)
YEL = (255, 245, 20)
CYA = (20, 235, 255)
MAG = (235, 70, 225)
PINK = (225, 120, 220)
BLU = (40, 40, 235)
GRN = (40, 210, 60)

WARM = [RED, RED, YEL, YEL, DRED, WH]
COOL = [CYA, MAG, PINK, BLU, WH]

# ---------------------------------------------------------------- glifos 8x8
G = {
 'skull': ["..####..", ".######.", "##.##.##", "##.##.##", "########", ".##..##.", "..####..", "..#..#.."],
 'X':     ["#......#", ".#....#.", "..#..#..", "...##...", "...##...", "..#..#..", ".#....#.", "#......#"],
 'Y':     ["........", ".#...#..", ".#...#..", "..###...", "...#....", "...#....", "...#....", "........"],
 'Z':     ["........", ".#####..", "....#...", "...#....", "..#.....", ".#####..", "........", "........"],
 'C':     ["........", ".####...", ".#......", ".#......", ".#......", ".####...", "........", "........"],
 'hash':  ["........", ".#..#...", "######..", ".#..#...", "######..", ".#..#...", "........", "........"],
 'arrow': ["........", "........", ".....#..", "######..", ".....#..", "........", "........", "........"],
 'plus':  ["........", "...#....", "...#....", ".#####..", "...#....", "...#....", "........", "........"],
 'box':   ["........", ".##.##..", ".##.##..", "........", ".##.##..", ".##.##..", "........", "........"],
 'slash': ["......#.", ".....#..", "....#...", "...#....", "..#.....", ".#......", "#.......", "........"],
 'bslash':["#.......", ".#......", "..#.....", "...#....", "....#...", ".....#..", "......#.", "........"],
 'paren': ["...##...", "..#.....", ".#......", ".#......", ".#......", "..#.....", "...##...", "........"],
 'ell':   ["........", ".#......", ".#......", ".#......", ".#......", ".####...", "........", "........"],
 'dia':   ["...#....", "..###...", ".#####..", "#######.", ".#####..", "..###...", "...#....", "........"],
 # toques locais
 'sun':   ["...#....", "#..#..#.", ".#####..", "#######.", ".#####..", "#..#..#.", "...#....", "........"],
 'wave':  ["........", "........", ".##...##", "#..#.#..", "....#...", "........", "........", "........"],
 'star':  ["...#....", "...#....", "#######.", ".#####..", "..#.#...", ".#...#..", "........", "........"],
 'fish':  ["........", "..###..#", ".#####.#", "#.#######", ".#####.#", "..###..#", "........", "........"],
 'caju':  ["...##...", "..#.....", ".#####..", "#######.", "#######.", ".#####..", "..###...", "........"],
}
GLYPHS = {k: np.array([[c == '#' for c in row[:8]] for row in v], bool) for k, v in G.items()}
SMALL = ['X', 'Y', 'Z', 'C', 'hash', 'arrow', 'plus', 'slash', 'bslash', 'paren', 'ell', 'box', 'skull']


# ---------------------------------------------------------------- helpers de desenho
def canvas():
    im = Image.new('L', (HI, HI), 0)
    return im, ImageDraw.Draw(im)

def S(v):  # coordenadas em 0..1 → HI
    return int(v * HI)

def P(pts):
    return [(S(x), S(y)) for x, y in pts]

def sea(d, y0, y1, rng, density=0.55):
    """mar 1-bit: tracinhos horizontais brancos"""
    y = S(y0)
    step = 10
    while y < S(y1):
        t = (y - S(y0)) / max(1, S(y1) - S(y0))
        x = rng.randint(-40, 0)
        while x < HI:
            ln = rng.randint(12, 50) * (0.4 + t)
            if rng.random() < density * (0.5 + t):
                d.rectangle([x, y, x + ln, y + 3 + int(3 * t)], fill=255)
            x += ln + rng.randint(8, 40)
        y += int(step * (0.6 + t * 0.8))

def sun(d, cx, cy, r):
    d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], fill=255)

def to_base(im, rng, rough=0.25):
    """desce para 128px 1-bit com bordas mastigadas"""
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), float) / 255
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((BASE, BASE), Image.BILINEAR), float) / 255
    noise = np.random.default_rng(rng.randint(0, 1 << 30)).random((BASE, BASE))
    return a > (0.5 + (noise - 0.5) * rough)


# ---------------------------------------------------------------- cenas
# cada cena devolve (máscara HI, lista de focos de cor [(x, y, raio, paleta, peso)])

def forte(rng):
    im, d = canvas()
    sun(d, 0.78, 0.2, 0.09)
    d.ellipse([S(0.68), S(0.22), S(0.88), S(0.27)], fill=0)       # nuvem cortando o sol
    sea(d, 0.6, 1.0, rng)
    # recife + forte em estrela (vista lateral em perspectiva)
    d.polygon(P([(0.02, 0.68), (0.98, 0.66), (1.0, 0.74), (0.0, 0.76)]), fill=255)
    d.polygon(P([(0.1, 0.66), (0.22, 0.5), (0.38, 0.55), (0.5, 0.44), (0.62, 0.55), (0.78, 0.5), (0.9, 0.66)]), fill=255)
    # muralha: faixa preta com seteiras
    d.rectangle([S(0.12), S(0.6), S(0.88), S(0.62)], fill=0)
    for i in range(9):
        x = 0.18 + i * 0.075
        d.rectangle([S(x), S(0.53), S(x + 0.018), S(0.58)], fill=0)
    # guaritas
    for x, y in [(0.22, 0.5), (0.5, 0.44), (0.78, 0.5)]:
        d.rectangle([S(x - 0.025), S(y - 0.07), S(x + 0.025), S(y)], fill=255)
        d.pieslice([S(x - 0.03), S(y - 0.11), S(x + 0.03), S(y - 0.04)], 180, 360, fill=255)
        d.rectangle([S(x - 0.008), S(y - 0.05), S(x + 0.008), S(y - 0.02)], fill=0)
    # portal
    d.pieslice([S(0.46), S(0.5), S(0.54), S(0.6)], 180, 360, fill=0)
    d.rectangle([S(0.46), S(0.55), S(0.54), S(0.62)], fill=0)
    # mastro e bandeira
    d.rectangle([S(0.5), S(0.2), S(0.506), S(0.37)], fill=255)
    d.polygon(P([(0.506, 0.2), (0.6, 0.23), (0.506, 0.26)]), fill=255)
    hot = [(0.78, 0.2, 0.22, WARM, 1.0), (0.5, 0.95, 0.35, COOL, 0.8), (0.1, 0.1, 0.2, COOL, 0.6)]
    return im, hot, ['sun', 'wave', 'fish', 'star']

def ponte(rng):
    im, d = canvas()
    sun(d, 0.2, 0.3, 0.07)
    sea(d, 0.72, 1.0, rng)
    # pilar em "A" invertido + cabos estaiados
    top = (0.55, 0.06)
    d.polygon(P([(0.52, 0.06), (0.58, 0.06), (0.6, 0.62), (0.5, 0.62)]), fill=255)
    d.rectangle([S(0.535), S(0.12), S(0.545), S(0.55)], fill=0)
    for i in range(1, 12):
        for side in (-1, 1):
            x = 0.55 + side * i * 0.04
            d.line([S(top[0] + side * 0.01), S(top[1] + 0.03 + i * 0.012), S(x), S(0.59)], fill=255, width=4)
    # tabuleiro curvo
    pts = [(x / 40, 0.6 - 0.05 * math.sin(math.pi * x / 40)) for x in range(41)]
    for a, b in zip(pts, pts[1:]):
        d.polygon(P([a, b, (b[0], b[1] + 0.04), (a[0], a[1] + 0.04)]), fill=255)
    # pilares do vão
    for x in (0.12, 0.3, 0.8, 0.92):
        y = 0.6 - 0.05 * math.sin(math.pi * x)
        d.rectangle([S(x - 0.01), S(y), S(x + 0.01), S(0.78)], fill=255)
    # silhueta da cidade ao fundo
    x = 0.0
    while x < 1.0:
        w = rng.uniform(0.03, 0.06); h = rng.uniform(0.04, 0.12)
        if not 0.47 < x < 0.62:
            d.rectangle([S(x), S(0.66 - h), S(x + w), S(0.66)], fill=255)
            for wy in np.arange(0.66 - h + 0.015, 0.65, 0.02):
                d.rectangle([S(x + 0.008), S(wy), S(x + w - 0.008), S(wy + 0.006)], fill=0)
        x += w + 0.01
    hot = [(0.2, 0.3, 0.2, WARM, 1.0), (0.55, 0.05, 0.18, COOL, 0.8), (0.8, 0.95, 0.3, WARM, 0.7), (0.1, 0.95, 0.25, COOL, 0.7)]
    return im, hot, ['wave', 'star', 'fish', 'sun']

def morro(rng):
    im, d = canvas()
    sun(d, 0.75, 0.16, 0.08)
    # morro: corpo branco com vegetação preta nas laterais e a "careca" de areia
    pts = [(0.0, 0.7), (0.12, 0.5), (0.3, 0.3), (0.45, 0.22), (0.58, 0.26), (0.75, 0.42), (0.92, 0.6), (1.0, 0.68), (1.0, 0.75), (0.0, 0.75)]
    d.polygon(P(pts), fill=255)
    # mato (manchas pretas) nas bordas, deixando a careca no meio
    for _ in range(140):
        x = rng.random(); y = rng.uniform(0.25, 0.72)
        if abs(x - 0.45) < 0.11 + (y - 0.22) * 0.35:
            continue
        r = rng.uniform(0.008, 0.025)
        d.ellipse([S(x - r), S(y - r), S(x + r), S(y + r)], fill=0)
    # praia + mar
    d.polygon(P([(0.0, 0.75), (1.0, 0.72), (1.0, 0.8), (0.0, 0.84)]), fill=255)
    sea(d, 0.84, 1.0, rng, 0.7)
    # coqueiros
    for cx in (0.08, 0.9):
        d.line([S(cx), S(0.78), S(cx + 0.03), S(0.58)], fill=255, width=7)
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            d.line([S(cx + 0.03), S(0.58), S(cx + 0.03 + 0.08 * math.cos(a)), S(0.58 + 0.05 * math.sin(a) + 0.02)], fill=255, width=6)
    hot = [(0.75, 0.16, 0.22, WARM, 1.0), (0.45, 0.25, 0.2, WARM, 0.6), (0.5, 0.95, 0.35, COOL, 0.9)]
    return im, hot, ['sun', 'wave', 'caju', 'fish']

def farol(rng):
    im, d = canvas()
    cx = 0.5
    # fachos: raios finos saindo da lanterna
    for side in (-1, 1):
        for k, (dy, wd) in enumerate([(-0.12, 10), (-0.04, 14), (0.04, 10)]):
            d.line([S(cx), S(0.17), S(cx + side * 0.7), S(0.17 + dy * 3)], fill=255, width=wd)
    # morro de Mãe Luiza
    d.polygon(P([(0.0, 0.8), (0.25, 0.74), (0.5, 0.7), (0.8, 0.73), (1.0, 0.78), (1.0, 1.0), (0.0, 1.0)]), fill=255)
    for _ in range(70):
        x = rng.random(); y = rng.uniform(0.77, 1.0)
        r = rng.uniform(0.015, 0.04)
        d.ellipse([S(x - r), S(y - r), S(x + r), S(y + r)], fill=0)
    # torre larga
    d.polygon(P([(cx - 0.12, 0.74), (cx - 0.075, 0.24), (cx + 0.075, 0.24), (cx + 0.12, 0.74)]), fill=255)
    # faixas pretas
    for i in range(3):
        y0 = 0.31 + i * 0.14
        w0 = 0.075 + (y0 - 0.24) * 0.09
        w1 = 0.075 + (y0 + 0.06 - 0.24) * 0.09
        d.polygon(P([(cx - w0 - 0.01, y0), (cx + w0 + 0.01, y0), (cx + w1 + 0.01, y0 + 0.06), (cx - w1 - 0.01, y0 + 0.06)]), fill=0)
    # porta
    d.pieslice([S(cx - 0.03), S(0.66), S(cx + 0.03), S(0.72)], 180, 360, fill=0)
    d.rectangle([S(cx - 0.03), S(0.69), S(cx + 0.03), S(0.74)], fill=0)
    # varanda, lanterna e cúpula
    d.rectangle([S(cx - 0.11), S(0.215), S(cx + 0.11), S(0.245)], fill=255)
    d.rectangle([S(cx - 0.06), S(0.12), S(cx + 0.06), S(0.215)], fill=255)
    d.rectangle([S(cx - 0.035), S(0.14), S(cx + 0.035), S(0.2)], fill=0)
    d.pieslice([S(cx - 0.07), S(0.06), S(cx + 0.07), S(0.17)], 180, 360, fill=255)
    d.rectangle([S(cx - 0.006), S(0.03), S(cx + 0.006), S(0.07)], fill=255)
    hot = [(0.5, 0.17, 0.14, WARM, 1.0), (0.08, 0.08, 0.2, COOL, 0.8), (0.92, 0.1, 0.2, COOL, 0.8),
           (0.15, 0.92, 0.22, WARM, 0.8), (0.85, 0.92, 0.22, WARM, 0.8)]
    return im, hot, ['star', 'dia', 'wave', 'sun']

def catedral(rng):
    im, d = canvas()
    # Catedral Metropolitana: grande "tenda" triangular com a cruz no alto
    d.polygon(P([(0.08, 0.82), (0.5, 0.12), (0.92, 0.82)]), fill=255)
    # nervuras pretas
    for i in range(1, 8):
        t = i / 8
        d.line([S(0.5), S(0.12), S(0.08 + 0.84 * t), S(0.82)], fill=0, width=5)
    # vitral central (losango + faixa)
    d.polygon(P([(0.5, 0.3), (0.58, 0.5), (0.5, 0.7), (0.42, 0.5)]), fill=0)
    d.polygon(P([(0.5, 0.36), (0.55, 0.5), (0.5, 0.64), (0.45, 0.5)]), fill=255)
    # cruz
    d.rectangle([S(0.49), S(0.0), S(0.51), S(0.14)], fill=255)
    d.rectangle([S(0.45), S(0.035), S(0.55), S(0.055)], fill=255)
    # escadaria
    for i in range(6):
        y = 0.82 + i * 0.03
        d.rectangle([S(0.04 - i * 0.01), S(y), S(0.96 + i * 0.01), S(y + 0.018)], fill=255)
    # porta
    d.rectangle([S(0.45), S(0.72), S(0.55), S(0.82)], fill=0)
    hot = [(0.5, 0.02, 0.2, WARM, 1.0), (0.1, 0.1, 0.25, COOL, 0.8), (0.9, 0.15, 0.25, COOL, 0.8), (0.2, 0.95, 0.25, WARM, 0.8), (0.8, 0.95, 0.25, WARM, 0.8)]
    return im, hot, ['star', 'plus', 'dia', 'box']

def arena(rng):
    im, d = canvas()
    # Arena das Dunas: casco de "pétalas" ondulado
    cx, cy = 0.5, 0.62
    d.pieslice([S(0.04), S(0.3), S(0.96), S(0.95)], 180, 360, fill=255)
    d.rectangle([S(0.04), S(0.62), S(0.96), S(0.75)], fill=255)
    n = 11
    for i in range(n + 1):
        a = math.pi + math.pi * i / n
        x = cx + 0.46 * math.cos(a); y = cy + 0.325 * math.sin(a)
        d.line([S(cx + 0.18 * math.cos(a)), S(cy + 0.08 * math.sin(a) + 0.08), S(x), S(y)], fill=0, width=6)
    # fresta entre pétalas e base
    d.rectangle([S(0.04), S(0.66), S(0.96), S(0.68)], fill=0)
    for i in range(14):
        x = 0.07 + i * 0.064
        d.rectangle([S(x), S(0.69), S(x + 0.03), S(0.74)], fill=0)
    # dunas na frente
    pts = [(0, 0.85)] + [(x / 30, 0.83 + 0.04 * math.sin(x / 30 * 7 + 1)) for x in range(31)] + [(1, 1), (0, 1)]
    d.polygon(P(pts), fill=255)
    for _ in range(60):
        x = rng.random(); y = rng.uniform(0.88, 1.0)
        d.line([S(x), S(y), S(x + 0.05), S(y - 0.01)], fill=0, width=3)
    # holofotes
    for x in (0.12, 0.88):
        d.rectangle([S(x - 0.005), S(0.15), S(x + 0.005), S(0.62)], fill=255)
        d.rectangle([S(x - 0.03), S(0.12), S(x + 0.03), S(0.16)], fill=255)
    hot = [(0.12, 0.13, 0.15, WARM, 1.0), (0.88, 0.13, 0.15, WARM, 1.0), (0.5, 0.3, 0.2, COOL, 0.7), (0.5, 0.95, 0.4, WARM, 0.7)]
    return im, hot, ['star', 'skull', 'box', 'hash']

def genipabu(rng):
    im, d = canvas()
    sun(d, 0.22, 0.2, 0.1)
    for i in range(4):  # faixas pretas cortando o sol (pôr do sol retrô)
        y = 0.22 + i * 0.022
        d.rectangle([S(0.1), S(y), S(0.34), S(y + 0.006 + i * 0.003)], fill=0)
    # duna de trás, branca
    crest = [(x / 40, 0.5 + 0.06 * math.sin(x / 40 * 4 + 0.6) + 0.02 * math.sin(x / 40 * 11)) for x in range(41)]
    d.polygon(P([(0, 1)] + crest + [(1, 1)]), fill=255)
    # caravana de dromedários em preto sobre a duna
    def drom(x, s):
        y = 0.5 + 0.06 * math.sin(x * 4 + 0.6) + 0.02 * math.sin(x * 11) + 0.03 * s
        d.ellipse([S(x), S(y), S(x + 0.1 * s), S(y + 0.05 * s)], fill=0)
        d.ellipse([S(x + 0.025 * s), S(y - 0.03 * s), S(x + 0.07 * s), S(y + 0.03 * s)], fill=0)
        d.line([S(x + 0.095 * s), S(y + 0.02 * s), S(x + 0.125 * s), S(y - 0.04 * s)], fill=0, width=int(9 * s))
        d.ellipse([S(x + 0.11 * s), S(y - 0.06 * s), S(x + 0.155 * s), S(y - 0.03 * s)], fill=0)
        for lx in (0.015, 0.032, 0.07, 0.087):
            d.line([S(x + lx * s), S(y + 0.04 * s), S(x + lx * s), S(y + 0.12 * s)], fill=0, width=int(6 * s))
    for x in (0.38, 0.56, 0.74):
        drom(x, 1.25)
    # duna da frente, preta com estrias brancas de vento
    front = [(x / 40, 0.78 + 0.05 * math.sin(x / 40 * 3 + 2.2)) for x in range(41)]
    d.polygon(P([(0, 1)] + front + [(1, 1)]), fill=0)
    d.line([(S(a), S(b)) for a, b in front], fill=255, width=7)
    for _ in range(45):
        x = rng.random(); yy = rng.uniform(0.86, 0.99)
        d.line([S(x), S(yy), S(x + rng.uniform(0.05, 0.12)), S(yy + 0.012)], fill=255, width=5)
    hot = [(0.22, 0.2, 0.2, WARM, 1.0), (0.9, 0.08, 0.2, COOL, 0.7), (0.15, 0.95, 0.25, WARM, 0.8), (0.85, 0.95, 0.2, COOL, 0.6)]
    return im, hot, ['sun', 'caju', 'star', 'skull']

SCENES = [
    ('01_forte_dos_reis_magos', forte),
    ('02_ponte_newton_navarro', ponte),
    ('03_morro_do_careca', morro),
    ('04_farol_de_mae_luiza', farol),
    ('05_catedral_metropolitana', catedral),
    ('06_arena_das_dunas', arena),
    ('07_dunas_de_genipabu', genipabu),
]


# ---------------------------------------------------------------- render
def stamp(out, gx, gy, glyph, fg, bg=None, px=4):
    """glifo 8x8 em pixel de 4px dentro do bloco de 32"""
    x0, y0 = gx * TILE, gy * TILE
    if bg is not None:
        out[y0:y0 + TILE, x0:x0 + TILE] = bg
    m = np.kron(glyph, np.ones((px, px), bool))
    sl = out[y0:y0 + TILE, x0:x0 + TILE]
    sl[m] = fg

def checker(out, gx, gy, a, b, step=4):
    x0, y0 = gx * TILE, gy * TILE
    yy, xx = np.mgrid[0:TILE, 0:TILE]
    m = ((xx // step + yy // step) % 2) == 0
    sl = out[y0:y0 + TILE, x0:x0 + TILE]
    sl[m] = a; sl[~m] = b

def stripes(out, gx, gy, a, b):
    x0, y0 = gx * TILE, gy * TILE
    yy, xx = np.mgrid[0:TILE, 0:TILE]
    m = ((xx + yy) // 4) % 2 == 0
    sl = out[y0:y0 + TILE, x0:x0 + TILE]
    sl[m] = a; sl[~m] = b

def triangle(out, gx, gy, a, b, rng):
    x0, y0 = gx * TILE, gy * TILE
    yy, xx = np.mgrid[0:TILE, 0:TILE]
    m = (xx > yy) if rng.random() < 0.5 else (xx + yy < TILE)
    m = np.kron(m[::4, ::4], np.ones((4, 4), bool))
    sl = out[y0:y0 + TILE, x0:x0 + TILE]
    sl[m] = a; sl[~m] = b

def render(name, fn, seed):
    rng = random.Random(seed)
    np.random.seed(seed)
    mask_im, hot, local = fn(rng)
    base = to_base(mask_im, rng)
    out = np.kron(base, np.ones((W // BASE, W // BASE), bool))
    out = np.where(out[..., None], np.array(WH, np.uint8), np.array(K, np.uint8)).astype(np.uint8)

    n = W // TILE
    # fração branca por bloco → borda branco/preto atrai os glifos (como na 01)
    wb = base.reshape(n, BASE // n, n, BASE // n).mean(axis=(1, 3))

    def heat(gx, gy):
        x, y = (gx + 0.5) / n, (gy + 0.5) / n
        best, pal = 0.0, COOL
        for hx, hy, r, p, w in hot:
            dd = math.hypot(x - hx, y - hy)
            v = w * math.exp(-(dd / r) ** 2)
            if v > best:
                best, pal = v, p
        return best, pal

    # 1) poeira: tracinhos vermelho-escuros e pontinhos coloridos sobre o preto
    for gy in range(n):
        for gx in range(n):
            if wb[gy, gx] < 0.15 and rng.random() < 0.09:
                g = GLYPHS[rng.choice(SMALL)]
                stamp(out, gx, gy, g, DRED if rng.random() < 0.85 else rng.choice([RED, BLU, MAG]))
    for _ in range(120):
        x, y = rng.randrange(0, W - 4, 4), rng.randrange(0, W - 4, 4)
        if (out[y, x] == 0).all():
            out[y:y + 4, x:x + 4] = rng.choice([GRN, GRN, YEL, BLU, MAG, RED, CYA])

    # 2) blocos teletexto em MANCHAS: crescimento aleatório a partir de cada foco,
    #    preferindo blocos de borda branco/preto (como as manchas da 01)
    taken = {}
    for hx, hy, r, pal, w in hot:
        cx, cy = int(hx * n), int(hy * n)
        target = int(w * (r * n) ** 2 * 1.6)
        front = [(min(n - 1, max(0, cx)), min(n - 1, max(0, cy)))]
        count = 0
        guard = 0
        while front and count < target and guard < target * 40:
            guard += 1
            i = rng.randrange(len(front))
            gx, gy = front[i]
            if (gx, gy) not in taken:
                if wb[gy, gx] > 0.8 and rng.random() < 0.8:
                    taken[(gx, gy)] = None      # branco sólido: preserva a silhueta
                else:
                    taken[(gx, gy)] = pal
                    count += 1
            nb = [(gx + dx, gy + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1))]
            nb = [(x, y) for x, y in nb if 0 <= x < n and 0 <= y < n and (x, y) not in taken
                  and math.hypot((x + .5) / n - hx, (y + .5) / n - hy) < r * 1.3]
            if nb:
                nb.sort(key=lambda t: -(1 - abs(wb[t[1], t[0]] - 0.5) * 2) - rng.random() * 1.2)
                front.append(nb[0])
            else:
                front.pop(i)
    # alguns blocos soltos perto das bordas, pra não ficar só mancha
    for gy in range(n):
        for gx in range(n):
            edge = 1 - abs(wb[gy, gx] - 0.5) * 2
            if (gx, gy) not in taken and edge > 0.6 and rng.random() < 0.04:
                taken[(gx, gy)] = heat(gx, gy)[1]

    for (gx, gy), pal in taken.items():
        if pal is None:
            continue
        c1 = rng.choice(pal)
        c2 = rng.choice([K, K, WH, rng.choice(pal)])
        if c2 == c1:
            c2 = K
        r = rng.random()
        if r < 0.26:
            checker(out, gx, gy, c1, c2, rng.choice([2, 4, 4, 8]))
        elif r < 0.38:
            out[gy * TILE:(gy + 1) * TILE, gx * TILE:(gx + 1) * TILE] = c1
        elif r < 0.45:
            stripes(out, gx, gy, c1, c2)
        elif r < 0.53:
            triangle(out, gx, gy, c1, c2, rng)
        elif r < 0.70:
            g = GLYPHS[rng.choice(local)]
            stamp(out, gx, gy, g, c1, c2)
        elif r < 0.78:
            stamp(out, gx, gy, GLYPHS['skull'], YEL if pal is WARM else WH, rng.choice([RED, K, BLU]))
        else:
            stamp(out, gx, gy, GLYPHS[rng.choice(SMALL)], c1, c2)

    # 3) olhos/pontos vermelhos — a assinatura da 01: alguns quadrados vermelhos sólidos no branco
    for _ in range(3):
        for _try in range(60):
            bx, by = rng.randrange(4, BASE - 6), rng.randrange(4, BASE - 6)
            if base[by:by + 3, bx:bx + 3].all():
                out[by * 8:by * 8 + 24, bx * 8:bx * 8 + 24] = RED if _try % 2 else K
                break

    return Image.fromarray(out)


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    here = os.path.dirname(os.path.abspath(__file__))
    od = os.path.join(here, 'natal')
    os.makedirs(od, exist_ok=True)
    thumbs = []
    for i, (name, fn) in enumerate(SCENES):
        im = render(name, fn, seed * 100 + i)
        path = os.path.join(od, f'{name}.png')
        im.save(path)
        thumbs.append(im.resize((341, 341), Image.NEAREST))
        print('ok', path)
    # folha de contato
    sheet = Image.new('RGB', (341 * 4 + 5 * 6, 341 * 2 + 3 * 6), (20, 20, 20))
    for i, t in enumerate(thumbs):
        sheet.paste(t, (6 + (i % 4) * 347, 6 + (i // 4) * 347))
    sheet.save(os.path.join(od, '_contato.png'))


if __name__ == '__main__':
    main()
