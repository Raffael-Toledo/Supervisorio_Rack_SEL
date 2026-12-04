# -*- coding: utf-8 -*-
"""
Gerador da tela de sinotico - Bancada SEL / SE Lab UNIFEI.
Direcao: alta performance escura, com coloracao por fonte (LT1 azul, LT2 verde).

Uma unica fonte de geometria gera:
  * EMF dos simbolos (cor unica, recolorida no E3 via OverrideFillMode/OverrideFillColor)
  * EMF do fundo (1920x1080): limpo e com o unifilar desenergizado (gabarito de encaixe)
  * PNG da tela em varios cenarios de operacao, folha de simbolos e verificacao GDI dos EMF
  * tabela de posicionamento para o E3 (px e Himetric)

Uso:  python gerar_ihm.py
Unidades: px de uma tela 1920x1080 a 96 dpi. 1 px = 2540/96 = 26,4583 Himetric (unidade do E3).
"""
import math
import os
import struct
import sys

sys.stdout.reconfigure(encoding="utf-8")

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)                      # .../IHM
DIR_SIMB = os.path.join(RAIZ, "emf", "simbolos")
DIR_FUNDO = os.path.join(RAIZ, "emf", "fundos")
DIR_PROTO = os.path.join(RAIZ, "prototipos")

HIMETRIC_POR_PX = 2540 / 96
TELA_W, TELA_H = 1920, 1080
# Tela real do projeto no E3 (Painel_SEL): 1920 x 1009 px = 50800 x 26696 Himetric. O fundo e as camadas
# sao desenhados em 1920 x 1080 e o E3 os estica para a tela; objetos de tamanho fixo (XControls,
# logotipos) tem o Y do centro escalado por K_Y para cair no mesmo lugar do desenho esticado.
TELA_H_E3 = 1009
K_Y = TELA_H_E3 / TELA_H

# ---------------------------------------------------------------------------
# Primitivas (tudo e poligono preenchido: solidos em um sentido, furos no outro)
# ---------------------------------------------------------------------------

def _area(r):
    return sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1]
               for i in range(len(r))) / 2


def _orient(r, solido=True):
    return r if (_area(r) > 0) == solido else list(reversed(r))


def rect(x, y, w, h):
    return [_orient([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])]


def moldura(x, y, w, h, s):
    return [_orient([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], True),
            _orient([(x + s, y + s), (x + w - s, y + s), (x + w - s, y + h - s), (x + s, y + h - s)], False)]


def seg(x1, y1, x2, y2, w):
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    return [_orient([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)])]


def circulo(cx, cy, r, n=72):
    return [_orient([(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n))
                     for i in range(n)])]


def anel(cx, cy, r, s, n=96):
    return [circulo(cx, cy, r, n)[0], _orient(circulo(cx, cy, r - s, n)[0], False)]


def poligono(pts):
    return [_orient(list(pts))]


def arco(cx, cy, r, a0, a1, w, n=24):
    """Arco grosso; angulos em graus no sistema da tela (y para baixo): 90 = para baixo."""
    po, pi = [], []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        po.append((cx + (r + w / 2) * math.cos(a), cy + (r + w / 2) * math.sin(a)))
        pi.append((cx + (r - w / 2) * math.cos(a), cy + (r - w / 2) * math.sin(a)))
    return [_orient(po + list(reversed(pi)))]


def deslocar(aneis, dx, dy):
    return [[(x + dx, y + dy) for x, y in r] for r in aneis]


# ---------------------------------------------------------------------------
# Simbolos (origem no canto superior esquerdo; pinos no centro das bordas)
# ---------------------------------------------------------------------------
TRACO = 3
LAMINA = 4


class Simbolo:
    def __init__(self, nome, w, h, aneis, pinos, descricao):
        self.nome, self.w, self.h, self.aneis, self.pinos, self.descricao = nome, w, h, aneis, pinos, descricao


def _secc(angulo, marca_x=False):
    cx, piv_y, L = 24, 42, 39
    a = rect(cx - 10, 0, 20, TRACO) + rect(cx - TRACO / 2, 0, TRACO, 6)        # contato fixo
    a += circulo(cx, piv_y, 4.5) + rect(cx - TRACO / 2, piv_y, TRACO, 48 - piv_y)  # articulacao
    t = math.radians(angulo)
    a += seg(cx, piv_y, cx - L * math.sin(t), piv_y - L * math.cos(t), LAMINA)
    if marca_x:
        a += seg(33, 15, 45, 27, 3) + seg(45, 15, 33, 27, 3)
    return 48, 48, a


def _disj(estado):
    if estado == "fechado":
        return 32, 32, rect(0, 0, 32, 32)
    a = moldura(0, 0, 32, 32, TRACO)
    if estado == "indefinido":
        a += seg(5, 5, 27, 27, 3) + seg(27, 5, 5, 27, 3)
    return 32, 32, a


TR_W, TR_H = 64, 48


def _bobina(y_base, para_baixo):
    """Enrolamento: 4 semicirculos lado a lado (r = 6), como na folha 0030."""
    r, a = 6, []
    a0, a1 = (0, 180) if para_baixo else (180, 360)
    for i in range(4):
        a += arco(8 + r + 2 * r * i, y_base, r, a0, a1, TRACO)
    return a


def construir_simbolos():
    S = {}

    def add(nome, wha, pinos, desc):
        w, h, a = wha
        S[nome] = Simbolo(nome, w, h, a, pinos, desc)

    pin_s = [(24, 0), (24, 48)]
    add("seccionadora_fechada", _secc(0), pin_s, "Seccionadora fechada")
    add("seccionadora_aberta", _secc(30), pin_s, "Seccionadora aberta (lamina a 30 graus)")
    add("seccionadora_indefinida", _secc(15, True), pin_s, "Seccionadora invalida 00/11 ou em transito")
    pin_d = [(16, 0), (16, 32)]
    add("disjuntor_fechado", _disj("fechado"), pin_d, "Disjuntor fechado (cheio)")
    add("disjuntor_aberto", _disj("aberto"), pin_d, "Disjuntor aberto (vazado, interior transparente)")
    add("disjuntor_indefinido", _disj("indefinido"), pin_d, "Disjuntor invalido 00/11 ou em transito")
    # transformador 64x48 em duas camadas: primario (bobina de cima) e secundario (de baixo)
    cx = TR_W // 2
    prim = rect(cx - TRACO / 2, 0, TRACO, 12) + _bobina(12, True)       # bobina 138 kV: y 12..19,5
    sec = _bobina(36, False) + rect(cx - TRACO / 2, 36, TRACO, 12)      # bobina 13,8 kV: y 28,5..36
    add("trafo_primario", (TR_W, TR_H, prim), [(cx, 0)], "TR1 primario 138 kV (sobrepor ao secundario)")
    add("trafo_secundario", (TR_W, TR_H, sec), [(cx, 48)], "TR1 secundario 13,8 kV (sobrepor ao primario)")
    add("seta_fonte_carga", (32, 24, poligono([(0, 0), (32, 0), (16, 24)])), [(16, 0), (16, 24)],
        "Seta de linha (LT) e de carga (AL)")
    add("no_barra", (16, 16, circulo(8, 8, 6)), [(8, 8)], "No de ligacao")
    add("alarme_p1", (16, 16, rect(1, 1, 14, 14)), [], "Alarme prioridade 1 - quadrado")
    add("alarme_p2", (16, 16, poligono([(8, 0), (16, 15), (0, 15)])), [], "Alarme prioridade 2 - triangulo")
    add("alarme_p3", (16, 16, poligono([(8, 0), (16, 8), (8, 16), (0, 8)])), [], "Alarme prioridade 3 - losango")
    add("qualidade_ruim", (16, 16, anel(8, 8, 7, 2) + seg(3, 13, 13, 3, 2)), [], "Qualidade ruim / sem comunicacao")
    add("marca_invalido", (16, 16, seg(2, 2, 14, 14, 3) + seg(14, 2, 2, 14, 3)), [], "Posicao invalida (00/11) - badge")
    return S


# ---------------------------------------------------------------------------
# Escritor EMF (registros escritos a mao -> quadro e escala deterministicos)
# ---------------------------------------------------------------------------
ESC = 16   # unidades logicas por px


def _rec(tipo, payload):
    size = 8 + len(payload)
    pad = (-size) % 4
    return struct.pack("<II", tipo, size + pad) + payload + b"\0" * pad


def _colorref(hexcor):
    h = hexcor.lstrip("#")
    return int(h[0:2], 16) | (int(h[2:4], 16) << 8) | (int(h[4:6], 16) << 16)


def escrever_emf(caminho, W, H, formas, descricao="IHM SE Lab"):
    try:
        _escrever_emf(caminho, W, H, formas, descricao)
    except PermissionError:
        print("AVISO: arquivo em uso (aberto no E3?), nao foi regravado:", caminho)


def _escrever_emf(caminho, W, H, formas, descricao):
    recs = [_rec(17, struct.pack("<I", 8)),                     # SETMAPMODE MM_ANISOTROPIC
            _rec(9, struct.pack("<ii", W * ESC, H * ESC)),      # SETWINDOWEXTEX
            _rec(11, struct.pack("<ii", W, H)),                 # SETVIEWPORTEXTEX
            _rec(19, struct.pack("<I", 2)),                     # SETPOLYFILLMODE WINDING
            _rec(18, struct.pack("<I", 1)),                     # SETBKMODE TRANSPARENT
            _rec(37, struct.pack("<I", 0x80000008))]            # SELECTOBJECT NULL_PEN
    for cor, aneis in formas:
        recs.append(_rec(39, struct.pack("<IIII", 1, 0, _colorref(cor), 0)))   # CREATEBRUSHINDIRECT
        recs.append(_rec(37, struct.pack("<I", 1)))
        pts = [(round(x * ESC), round(y * ESC)) for r in aneis for (x, y) in r]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        body = struct.pack("<iiii", math.floor(min(xs) / ESC), math.floor(min(ys) / ESC),
                           math.ceil(max(xs) / ESC), math.ceil(max(ys) / ESC))
        body += struct.pack("<II", len(aneis), len(pts))
        body += b"".join(struct.pack("<I", len(r)) for r in aneis)
        body += b"".join(struct.pack("<hh", x, y) for x, y in pts)
        recs.append(_rec(91, body))                                # POLYPOLYGON16
        recs.append(_rec(37, struct.pack("<I", 0x80000005)))     # NULL_BRUSH
        recs.append(_rec(40, struct.pack("<I", 1)))              # DELETEOBJECT
    eof = struct.pack("<IIIII", 14, 20, 0, 16, 20)
    desc = ("Claude IHM\0" + descricao + "\0\0").encode("utf-16le")
    desc += b"\0" * ((-len(desc)) % 4)
    hdr_size = 108 + len(desc)
    total = hdr_size + sum(len(r) for r in recs) + len(eof)
    header = struct.pack(
        "<II iiii iiii IIIIHHIII ii ii III ii",
        1, hdr_size,
        0, 0, W - 1, H - 1,                                        # rclBounds (px)
        0, 0, round(W * HIMETRIC_POR_PX), round(H * HIMETRIC_POR_PX),  # rclFrame (0,01 mm)
        0x464D4520, 0x10000, total, len(recs) + 2, 2, 0,
        len(desc) // 2, 108, 0,
        1920, 960, 508, 254,                                       # dispositivo de referencia 96 dpi exato
        0, 0, 0,
        508000, 254000)
    with open(caminho, "wb") as f:
        f.write(header + desc + b"".join(recs) + eof)


# ---------------------------------------------------------------------------
# Paleta (alta performance escura + cores de fonte)
# ---------------------------------------------------------------------------
P = dict(
    fundo="#23272C",        # tela
    painel="#2B3036",       # painel do unifilar
    zona="#2B3036",         # (alias usado nas "pontes" de cruzamento)
    borda="#363C43",        # filetes de 1 px e borda do painel
    cabecalho="#1C1F23", barra_inf="#1C1F23",
    texto="#E6EAEE", texto2="#8E99A4", texto3="#5F6A75",
    lt1="#4C9AFF",          # energizado pela Linha 1
    lt2="#3DCC7A",          # energizado pela Linha 2
    paralelo="#E9EDF0",     # energizado pelas duas (paralelismo TPPM)
    morto="#59626C",        # desenergizado
    invalido="#E255E2", p1="#FF5040", p2="#FFC21A", p3="#B79CFF",
)
COR_FONTE = {0: P["morto"], 1: P["lt1"], 2: P["lt2"], 3: P["paralelo"]}

# ---------------------------------------------------------------------------
# Leiaute (grade de 8 px; o unifilar fica centrado na tela)
# ---------------------------------------------------------------------------
X1, X1B, X2B, X2 = 640, 736, 1184, 1280
Y_B1, Y_BP, Y_BT = 368, 648, 696
BARRA_X0, BARRA_X1 = 544, 1376
CW = {"138": 4, "13k8": 2}
BW = {"138": 8, "13k8": 6}
CAB_H = 64
RODAPE_Y = 1024
PAINEL = (24, 80, 1872, 928, 12)      # x, y, w, h, raio
# logos (PNG com transparencia, inseridos como Figura no E3): arquivo, x, y, w, h
LOGOS = [("unifei_marca_mono.png", 24, 12, 40, 40), ("unifei_palavra_mono.png", 74, 26, 64, 12),
         ("sel_mono.png", 1854, 19, 42, 26)]
FILETES = [(156, 18, 1, 28), (1836, 18, 1, 28), (1690, 18, 1, 28), (1500, 18, 1, 28)]   # separadores verticais do cabecalho
TR_Y = 472

# equipamento: tipo, coluna, topo do quadro, no de cima, no de baixo, tag leitura, coil
EQUIP = {
    "S1": ("secc", X1, 152, "LT1", "n1a", "di0", "cl0"),
    "D1": ("disj", X1, 224, "n1a", "n1b", "di4", "cl2"),
    "S2": ("secc", X1, 280, "n1b", "B1", "di2", "cl1"),
    "S3": ("secc", X2, 152, "LT2", "n2a", "di6", None),
    "D2": ("disj", X2, 224, "n2a", "n2b", "di10", None),
    "S4": ("secc", X2, 280, "n2b", "B1", "di8", None),
    "S5": ("secc", X1, 392, "B1", "TRp", "di12", "cl6"),
    "D3": ("disj", X1, 552, "TRs", "BP", "di14", "cl7"),
    "D6": ("disj", X2, 560, "BT", "BP", "di28", None),
    "S6": ("secc", X1, 720, "BP", "n4", "di16", None),
    "D4": ("disj", X1, 792, "n4", "AL1", "di20", None),
    "S7": ("secc", X1B, 720, "BT", "AL1", "di18", None),
    "S9": ("secc", X2, 720, "BP", "n5", "di24", None),
    "D5": ("disj", X2, 792, "n5", "AL2", "di26", None),
    "S8": ("secc", X2B, 720, "BT", "AL2", "di22", None),
}

# condutores: id, nivel, no eletrico, pontos
CONDUTORES = [
    ("LT1_S1", "138", "LT1", [(X1, 128), (X1, 152)]),
    ("S1_D1", "138", "n1a", [(X1, 200), (X1, 224)]),
    ("D1_S2", "138", "n1b", [(X1, 256), (X1, 280)]),
    ("S2_B1", "138", "B1", [(X1, 328), (X1, Y_B1)]),
    ("LT2_S3", "138", "LT2", [(X2, 128), (X2, 152)]),
    ("S3_D2", "138", "n2a", [(X2, 200), (X2, 224)]),
    ("D2_S4", "138", "n2b", [(X2, 256), (X2, 280)]),
    ("S4_B1", "138", "B1", [(X2, 328), (X2, Y_B1)]),
    ("B1_S5", "138", "B1", [(X1, Y_B1), (X1, 392)]),
    ("S5_TR", "138", "TRp", [(X1, 440), (X1, TR_Y)]),
    ("TR_D3", "13k8", "TRs", [(X1, TR_Y + TR_H), (X1, 552)]),
    ("D3_BP", "13k8", "BP", [(X1, 584), (X1, Y_BP)]),
    ("BP_D6", "13k8", "BP", [(X2, Y_BP), (X2, 592)]),
    ("D6_BT", "13k8", "BT", [(X2, 560), (X2, 520), (X2B, 520), (X2B, Y_BT)]),
    ("BP_S6", "13k8", "BP", [(X1, Y_BP), (X1, 720)]),
    ("S6_D4", "13k8", "n4", [(X1, 768), (X1, 792)]),
    ("D4_AL1", "13k8", "AL1", [(X1, 824), (X1, 904)]),
    ("BT_S7", "13k8", "BT", [(X1B, Y_BT), (X1B, 720)]),
    ("S7_AL1", "13k8", "AL1", [(X1B, 768), (X1B, 880), (X1, 880)]),
    ("BP_S9", "13k8", "BP", [(X2, Y_BP), (X2, 720)]),
    ("S9_D5", "13k8", "n5", [(X2, 768), (X2, 792)]),
    ("D5_AL2", "13k8", "AL2", [(X2, 824), (X2, 904)]),
    ("BT_S8", "13k8", "BT", [(X2B, Y_BT), (X2B, 720)]),
    ("S8_AL2", "13k8", "AL2", [(X2B, 768), (X2B, 880), (X2, 880)]),
]
BARRAS = [("B1", "138", Y_B1, "B1 · 138 kV"), ("BP", "13k8", Y_BP, "BP · 13,8 kV"),
          ("BT", "13k8", Y_BT, "BT · 13,8 kV")]
NOS = [(X1, Y_B1, "B1"), (X2, Y_B1, "B1"), (X1, Y_BP, "BP"), (X2, Y_BP, "BP"),
       (X1B, Y_BT, "BT"), (X2B, Y_BT, "BT"), (X1, 880, "AL1"), (X2, 880, "AL2")]
SETAS = [("LT1", X1, 104), ("LT2", X2, 104), ("AL1", X1, 904), ("AL2", X2, 904)]
CRUZAMENTOS = [(X1, Y_BT), (X2, Y_BT), (X2B, Y_BP)]   # condutor passa por cima da barra
SECOES = [("LINHAS DE TRANSMISSÃO", "138 kV", 112),
          ("TRANSFORMAÇÃO", "138 / 13,8 kV", 416),
          ("ALIMENTADORES", "13,8 kV", 728)]


def ret_arred(x, y, w, h, r, n=10):
    pts = []
    for cx, cy, a0 in [(x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)]:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def condutor_aneis(pts, w):
    a, ext = [], (w / 2 if len(pts) > 2 else 0)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x1 == x2:
            a += rect(x1 - w / 2, min(y1, y2) - ext, w, abs(y2 - y1) + 2 * ext)
        else:
            a += rect(min(x1, x2) - w / 2, y1 - w / 2, abs(x2 - x1) + w, w)
    return a


def topo_simbolo(nome):
    tipo, cx, y = EQUIP[nome][:3]
    return cx - (24 if tipo == "secc" else 16), y


# ---------------------------------------------------------------------------
# Energizacao por fonte (mascara de bits: 1 = LT1, 2 = LT2, 3 = paralelo)
# A mesma logica esta em VBScript no README para o E3.
# ---------------------------------------------------------------------------

def propagar(fechados, lt1_ok=True, lt2_ok=True):
    m = {n: 0 for n in ["LT1", "n1a", "n1b", "B1", "LT2", "n2a", "n2b", "TRp", "TRs",
                        "BP", "BT", "n4", "AL1", "n5", "AL2"]}
    m["LT1"] = 1 if lt1_ok else 0
    m["LT2"] = 2 if lt2_ok else 0
    ramos = [(a, b) for k, (_, _, _, a, b, *_r) in EQUIP.items() if k in fechados] + [("TRp", "TRs")]
    for _ in range(len(m)):
        for a, b in ramos:
            v = m[a] | m[b]
            m[a] = m[b] = v
    return m


def cor_equip(nome, m):
    a, b = EQUIP[nome][3], EQUIP[nome][4]
    return COR_FONTE[m[a] or m[b]]


CENARIOS = [
    ("1_normal_LT1", "Condição normal · LT1 alimentando, LT2 em espera",
     set(EQUIP) - {"D2", "S7", "S8", "D6"}, True, True),
    ("2_transferencia_LT2", "Transferência para a LT2 · D1 aberto, D2 fechado",
     set(EQUIP) - {"D1", "S7", "S8", "D6"}, True, True),
    ("3_paralelismo_TPPM", "Transferência programada (TPPM) · LT1 e LT2 em paralelo",
     set(EQUIP) - {"S7", "S8", "D6"}, True, True),
    ("4_desvio_D4", "Desvio do D4 · Carga 1 pela barra de transferência (D6 + S7)",
     set(EQUIP) - {"D2", "S8", "D4", "S6"}, True, True),
]

# ---------------------------------------------------------------------------
# Camadas
# ---------------------------------------------------------------------------

def camadas_fundo(com_unifilar):
    x, y, w, h, r = PAINEL
    F = [(P["fundo"], rect(0, 0, TELA_W, TELA_H)),
         (P["cabecalho"], rect(0, 0, TELA_W, CAB_H)), (P["borda"], rect(0, CAB_H - 1, TELA_W, 1)),
         (P["barra_inf"], rect(0, RODAPE_Y, TELA_W, TELA_H - RODAPE_Y)), (P["borda"], rect(0, RODAPE_Y, TELA_W, 1)),
         (P["borda"], [_orient(ret_arred(x, y, w, h, r), True)]),
         (P["painel"], [_orient(ret_arred(x + 1, y + 1, w - 2, h - 2, r - 1), True)])]
    for fx, fy, fw, fh in FILETES:
        F.append((P["borda"], rect(fx, fy, fw, fh)))
    for _, _, sy in SECOES:                      # marca curta acima de cada titulo de secao
        F.append((P["texto3"], rect(56, sy - 22, 16, 2)))
    F.append((P["texto3"], rect(1520, 112 - 22, 16, 2)))   # marca do bloco RESUMO
    if com_unifilar:
        F += camadas_unifilar({})
    return F


def camadas_unifilar(m):
    F, c = [], (lambda no: COR_FONTE[m.get(no, 0)])
    for bid, niv, y, _ in BARRAS:
        F.append((c(bid), rect(BARRA_X0, y - BW[niv] / 2, BARRA_X1 - BARRA_X0, BW[niv])))
    for x, y in CRUZAMENTOS:
        F.append((P["painel"], rect(x - 4, y - 5, 8, 10)))
    for _, niv, no, pts in CONDUTORES:
        F.append((c(no), condutor_aneis(pts, CW[niv])))
    for x, y, no in NOS:
        F.append((c(no), circulo(x, y, 6)))
    for no, cx, y in SETAS:
        F.append((c(no), deslocar(SIMB["seta_fonte_carga"].aneis, cx - 16, y)))
    return F


def camadas_equipamentos(fechados, m, invalidos=(), cores=None):
    F = []
    for nome, (tipo, cx, y, *_ ) in EQUIP.items():
        if nome in invalidos:
            est, cor = "indefinido", P["invalido"]
        else:
            est = "fechado" if nome in fechados else "aberto"
            cor = COR_FONTE[cores[nome]] if cores else cor_equip(nome, m)
        base = ("seccionadora_" + {"fechado": "fechada", "aberto": "aberta", "indefinido": "indefinida"}[est]
                if tipo == "secc" else "disjuntor_" + est)
        x0, y0 = topo_simbolo(nome)
        F.append((cor, deslocar(SIMB[base].aneis, x0, y0)))
    F.append((COR_FONTE[m["TRs"]], deslocar(SIMB["trafo_secundario"].aneis, X1 - TR_W // 2, TR_Y)))
    F.append((COR_FONTE[m["TRp"]], deslocar(SIMB["trafo_primario"].aneis, X1 - TR_W // 2, TR_Y)))
    return F


# ---------------------------------------------------------------------------
# PNG (matplotlib, 1 px = 1 unidade)
# ---------------------------------------------------------------------------

def novo_canvas(W, H):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(W / 72, H / 72), dpi=72)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    return fig, ax


def salvar(fig, caminho):
    import matplotlib.pyplot as plt
    fig.savefig(caminho, dpi=72)
    plt.close(fig)


def pintar(ax, camadas):
    from matplotlib.path import Path
    from matplotlib.patches import PathPatch
    for cor, aneis in camadas:
        verts, codes = [], []
        for r in aneis:
            verts += list(r) + [r[0]]
            codes += [Path.MOVETO] + [Path.LINETO] * (len(r) - 1) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), facecolor=cor, edgecolor="none", lw=0))


def txt(ax, x, y, s, cor, tam=13, peso="normal", ha="left", va="center"):
    ax.text(x, y, s, color=cor, fontsize=tam, fontweight=peso, ha=ha, va=va, family="Segoe UI")


def logos(ax):
    from PIL import Image
    import numpy as np
    for arq, x, y, w, h in LOGOS:
        im = Image.open(os.path.join(RAIZ, "logos", arq)).convert("RGBA").resize((w * 4, h * 4), Image.LANCZOS)
        ax.imshow(np.asarray(im), extent=(x, x + w, y + h, y), interpolation="antialiased", zorder=5)
    ax.set_xlim(0, TELA_W); ax.set_ylim(TELA_H, 0); ax.set_aspect("auto")


def tela(chave, titulo, fechados, lt1, lt2, invalidos=()):
    m, cores = modelo_simples(fechados)          # o mesmo modelo que o E3 vai usar
    fig, ax = novo_canvas(TELA_W, TELA_H)
    pintar(ax, camadas_fundo(False))
    pintar(ax, camadas_unifilar(m))
    pintar(ax, camadas_equipamentos(fechados, m, invalidos, cores))

    # cabecalho
    logos(ax)
    txt(ax, 172, 25, "Subestação Laboratório", P["texto"], 16, "semibold")
    txt(ax, 172, 45, "Bancada de manobras SEL  ·  Sinótico", P["texto2"], 11)
    txt(ax, 1674, 25, "Comunicação OK", P["texto"], 13, "semibold", "right")
    txt(ax, 1674, 45, "RTAC SEL-2241  ·  192.168.1.40", P["texto2"], 11, "normal", "right")
    txt(ax, 1820, 25, "14:41:10", P["texto"], 18, "semibold", "right")
    txt(ax, 1820, 45, "qui, 03 dez 2026", P["texto2"], 11, "normal", "right")

    # secoes (coluna de rotulos a esquerda)
    for tit, sub, sy in SECOES:
        txt(ax, 56, sy - 4, tit, P["texto2"], 11, "semibold")
        txt(ax, 56, sy + 14, sub, P["texto3"], 11)
    # resumo (coluna da direita, mesmo ritmo da coluna de secoes)
    rx0, rx1 = 1520, 1864
    txt(ax, rx0, 108, "RESUMO", P["texto2"], 11, "semibold")
    nome_fonte = {0: ("Sem tensão", P["p2"]), 1: ("LT1", P["lt1"]), 2: ("LT2", P["lt2"]),
                  3: ("LT1 + LT2 em paralelo", P["paralelo"])}
    via = lambda carga: ("Alimentada", P["texto"]) if m[carga] else ("Sem tensão", P["p2"])
    linhas = [("Fonte", nome_fonte[m["B1"]]),
              ("Carga 1", via("AL1")),
              ("Carga 2", via("AL2")),
              ("Barra de transferência", ("Em uso", P["texto"]) if m["BT"] else ("Livre", P["texto2"]))]
    for i, (rot, (val, cor)) in enumerate(linhas):
        y = 140 + i * 30
        txt(ax, rx0, y, rot, P["texto2"], 12)
        txt(ax, rx1, y, val, cor, 12, "semibold", "right")
        if i < len(linhas) - 1:
            pintar(ax, [(P["borda"], rect(rx0, y + 15, rx1 - rx0, 1))])

    for bid, niv, y, rot in BARRAS:
        nome, kv = rot.split(" · ")
        txt(ax, BARRA_X0 - 16, y - 8, nome, P["texto"], 12, "bold", "right")
        txt(ax, BARRA_X0 - 16, y + 9, kv, P["texto3"], 10, "normal", "right")
    for rot, cx, ok in [("LT1", X1, lt1), ("LT2", X2, lt2)]:
        txt(ax, cx, 92, rot, COR_FONTE[1 if rot == "LT1" else 2], 14, "bold", "center")
    for rot, sub, cx in [("AL1", "Carga 1", X1), ("AL2", "Carga 2", X2)]:
        txt(ax, cx, 944, rot, P["texto"], 13, "bold", "center")
        txt(ax, cx, 962, sub, P["texto2"], 11, "normal", "center")
    txt(ax, X1 + 44, TR_Y + 18, "TR1", P["texto"], 13, "bold")
    txt(ax, X1 + 44, TR_Y + 36, "138 / 13,8 kV", P["texto3"], 10)
    for nome, (tipo, cx, y, *_ ) in EQUIP.items():
        h = 48 if tipo == "secc" else 32
        txt(ax, cx + (30 if tipo == "secc" else 22), y + h / 2, nome, P["texto"], 13, "bold")

    # rodape: legenda compacta
    y = RODAPE_Y + 28
    x = 24
    for k, r, w in [("lt1", "Linha 1", 104), ("lt2", "Linha 2", 104), ("paralelo", "Paralelo LT1 + LT2", 168),
                    ("morto", "Sem tensão", 124)]:
        pintar(ax, [(P[k], circulo(x + 5, y, 5))]); txt(ax, x + 16, y, r, P["texto2"], 11); x += w
    pintar(ax, [(P["borda"], rect(x, y - 10, 1, 20))]); x += 24
    for sn, r, k, dy, w in [("disjuntor_fechado", "Fechado", 0.44, -7, 90), ("disjuntor_aberto", "Aberto", 0.44, -7, 84)]:
        an = [[(x + px * k, y + dy + py * k) for px, py in rr] for rr in SIMB[sn].aneis]
        pintar(ax, [(P["texto2"], an)]); txt(ax, x + 22, y, r, P["texto2"], 11); x += w
    pintar(ax, [(P["borda"], rect(x, y - 10, 1, 20))]); x += 24
    for b, r, w in [("marca_invalido", "Posição inválida", 140), ("qualidade_ruim", "Sem dado", 100)]:
        an = [[(x + px * 0.75, y - 6 + py * 0.75) for px, py in rr] for rr in SIMB[b].aneis]
        pintar(ax, [(P["invalido"], an)]); txt(ax, x + 18, y, r, P["texto2"], 11); x += w
    txt(ax, 1896, y, "Protótipo  ·  " + titulo, P["texto3"], 11, "normal", "right")

    caminho = os.path.join(DIR_PROTO, f"sinotico_{chave}.png")
    salvar(fig, caminho)
    return caminho


def folha_simbolos():
    """Cada simbolo nas 4 cores de fonte + invalido, em escala 2x."""
    itens = ["seccionadora_fechada", "seccionadora_aberta", "seccionadora_indefinida", "disjuntor_fechado",
             "disjuntor_aberto", "disjuntor_indefinido", "trafo", "seta_fonte_carga", "no_barra"]
    cores = [("lt1", "Linha 1"), ("lt2", "Linha 2"), ("paralelo", "Paralelo"), ("morto", "Desenergizado"),
             ("invalido", "Inválido")]
    Z, cw, lh = 2, 150, 170
    W, H = 220 + len(itens) * cw, 80 + len(cores) * lh
    fig, ax = novo_canvas(W, H)
    pintar(ax, [(P["fundo"], rect(0, 0, W, H))])
    for j, n in enumerate(itens):
        txt(ax, 220 + j * cw + 64, 40, n.replace("_", " "), P["texto2"], 11, "normal", "center")
    for i, (ck, rot) in enumerate(cores):
        y = 80 + i * lh
        txt(ax, 24, y + 64, rot, P["texto"], 14, "semibold")
        for j, n in enumerate(itens):
            x = 220 + j * cw
            nomes = ["trafo_primario", "trafo_secundario"] if n == "trafo" else [n]
            for sn in nomes:
                s = SIMB[sn]
                ox = x + (128 - s.w * Z) / 2
                an = [[(ox + px * Z, y + 16 + py * Z) for px, py in r] for r in s.aneis]
                pintar(ax, [(P[ck], an)])
    caminho = os.path.join(DIR_PROTO, "simbolos_cores.png")
    salvar(fig, caminho)
    return caminho


def verificar_emf():
    from PIL import Image, ImageDraw
    arquivos = sorted(f for f in os.listdir(DIR_SIMB) if f.endswith(".emf"))
    Z, cols = 4, 6
    cel = 64 * Z + 40
    folha = Image.new("RGB", (cols * cel, math.ceil(len(arquivos) / cols) * (cel + 24)), "white")
    d = ImageDraw.Draw(folha)
    for i, f in enumerate(arquivos):
        im = Image.open(os.path.join(DIR_SIMB, f))
        im.load(dpi=96 * Z)
        im = im.convert("RGB")
        x, y = (i % cols) * cel + 20, (i // cols) * (cel + 24) + 20
        d.rectangle([x - 1, y - 1, x + im.size[0], y + im.size[1]], outline="#c00000")
        folha.paste(im, (x, y))
        d.text((x, y + 64 * Z + 4), f, fill="black")
    folha.save(os.path.join(DIR_PROTO, "verificacao_emf_gdi.png"))
    im = Image.open(os.path.join(DIR_FUNDO, "fundo_unifilar.emf"))
    im.load(dpi=96)
    im.convert("RGB").save(os.path.join(DIR_PROTO, "verificacao_fundo_gdi.png"))


def escrever_tabela():
    hm = lambda v: f"{v * HIMETRIC_POR_PX:.0f}"
    L = [f"# Tabela de posicionamento no E3 (tela {TELA_W} x {TELA_H_E3})", "",
         "Gerada por `gerador/gerar_ihm.py`. X/Y = canto superior esquerdo do objeto.",
         "Himetric = px x 26,4583. No E3, digite X, Y, Width e Height em Himetric.", "",
         f"A tela do projeto tem {TELA_W} x {TELA_H_E3} px ({hm(TELA_W)} x {TELA_H_E3 * HIMETRIC_POR_PX:.0f} Himetric).",
         "O fundo foi desenhado em 1920 x 1080 e fica esticado na tela. As 8 linhas já são geradas em",
         "1920 x 1009 (sem esticar), e os objetos de tamanho fixo (XControls, logotipos) têm o Y corrigido.", "",
         "## Fundo e camadas: todos com o MESMO retângulo", "",
         f"**X 0, Y 0, Width {hm(TELA_W)}, Height {TELA_H_E3 * HIMETRIC_POR_PX:.0f}** (a tela inteira).", "",
         "Camadas: acima do fundo e abaixo dos XControls. Em cada uma: OverrideFillMode = 2 e "
         "OverrideFillColor por Tabela (0 = 7103065, 1 = 16751180, 2 = 8047677, 3 = 15789545) a partir da coluna Cor.", "",
         "| Arquivo | Cor ← | Contém |", "|---|---|---|"]
    for g, (cor, cont) in REGIOES.items():
        fonte = cor if cor.startswith("fixo") else "Dados.Topologia1." + cor
        L.append(f"| emf/linhas/linha_{g}.emf | {fonte} | {cont} |")
    L += ["", "\"fixo\": sem associação, só OverrideFillColor = 16751180 (LT1) ou 8047677 (LT2).", "",
          "## Equipamentos (XControls `Disjuntor` / `Seccionadora`, os que já estão montados)", "",
          "| Equip. | XControl | X | Y | Width | Height | Fonte ← | Fechado ← | Coil |",
          "|---|---|---|---|---|---|---|---|---|"]
    for nome, (tipo, cx, y, a, b, tag, coil) in EQUIP.items():
        c = XC["XSeccionadora" if tipo == "secc" else "XDisjuntor"]
        x0, y0 = origem_xcontrol_e3(nome)
        v = COR_EQUIP_SIMPLES[nome]
        fonte = f"fixo {v}" if isinstance(v, int) else "Dados.Topologia1." + v
        L.append(f"| {nome} | {'Seccionadora' if tipo == 'secc' else 'Disjuntor'} | {hm(x0)} | {hm(y0)} "
                 f"| {hm(c['W'])} | {hm(c['H'])} | {fonte} | {tag} | {coil or '-'} |")
    L += ["", "## Cabeçalho: logotipos (Figura PNG, inserida como Recurso)", "",
          "| Arquivo | X px | Y px | W x H px | X | Y | Width | Height |", "|---|---|---|---|---|---|---|---|"]
    for arq, x, y, w, h in LOGOS:
        y = (y + h / 2) * K_Y - h / 2                      # centro acompanha o cabecalho esticado
        L.append(f"| logos/{arq} | {x} | {y:.1f} | {w} x {h} | {hm(x)} | {hm(y)} | {hm(w)} | {hm(h)} |")
    L += ["", "Cabeçalho, painel, rodapé, filetes e marcas das seções já estão no `fundo_limpo.emf`.",
          f"Painel arredondado: X {PAINEL[0]}, Y {PAINEL[1]}, {PAINEL[2]} x {PAINEL[3]} px, raio {PAINEL[4]} px."]
    with open(os.path.join(RAIZ, "tabela_posicoes_e3.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


# ---------------------------------------------------------------------------
# XControls: geometria interna (px) - usada na previa e na folha de montagem
# ---------------------------------------------------------------------------
XC = {
    "XDisjuntor": dict(W=80, H=32, fig=(0, 0, 32, 32), txt=(38, 0, 26, 32), badge=(64, 8, 16, 16),
                       fechado="disjuntor_fechado", aberto="disjuntor_aberto"),
    "XSeccionadora": dict(W=96, H=48, fig=(0, 0, 48, 48), txt=(54, 0, 26, 48), badge=(80, 16, 16, 16),
                          fechado="seccionadora_fechada", aberto="seccionadora_aberta"),
}


def previa_xcontrols():
    Z = 2
    casos = [("Fechado", True, 0, False, False), ("Aberto", False, 0, False, False)]
    fontes = [(1, "Fonte 1 · LT1"), (2, "Fonte 2 · LT2"), (3, "Fonte 3 · paralelo"), (0, "Fonte 0 · sem tensão")]
    extras = [("Invalido = True", True, 1, True, False), ("SemDado = True", False, 1, False, True)]
    col_w, lin_h = 300, 140
    W = 260 + 6 * col_w
    H = 90 + 2 * lin_h * 1 + 40
    fig, ax = novo_canvas(W, H)
    pintar(ax, [(P["fundo"], rect(0, 0, W, H))])
    for i, (nome_xc, rot) in enumerate([("XDisjuntor", "D1"), ("XSeccionadora", "S1")]):
        c = XC[nome_xc]
        y = 70 + i * lin_h
        txt(ax, 24, y + c["H"] * Z / 2, nome_xc, P["texto"], 16, "bold")
        col = 0
        itens = []
        for f, frot in fontes:
            for est, fech in [("fechado", True), ("aberto", False)]:
                itens.append((f"{frot.split(' · ')[1]} · {est}", fech, f, False, False))
        itens = [itens[0], itens[1], itens[2], itens[3], itens[6], itens[7]] + extras
        for k, (leg, fech, fonte, inv, semd) in enumerate(itens):
            x = 260 + (k % 8) * 220
            ox, oy = x, y
            cor = COR_FONTE[fonte]
            s = SIMB[c["fechado"] if fech else c["aberto"]]
            fx, fy = c["fig"][:2]
            pintar(ax, [(cor, [[(ox + (fx + px) * Z, oy + (fy + py) * Z) for px, py in r] for r in s.aneis])])
            tx, ty, tw, th = c["txt"]
            txt(ax, ox + tx * Z, oy + (ty + th / 2) * Z, rot, P["texto"], 26, "bold")
            bx, by, bw, bh = c["badge"]
            if inv or semd:
                b = SIMB["marca_invalido" if inv else "qualidade_ruim"]
                pintar(ax, [(P["invalido"], [[(ox + (bx + px) * Z, oy + (by + py) * Z) for px, py in r] for r in b.aneis])])
            pintar(ax, [(P["morto"], moldura(ox - 1, oy - 1, c["W"] * Z + 2, c["H"] * Z + 2, 1))])
            txt(ax, ox, oy + c["H"] * Z + 16, leg, P["texto2"], 11)
    salvar(fig, os.path.join(DIR_PROTO, "xcontrols_estados.png"))


SIMB = construir_simbolos()


# ---------------------------------------------------------------------------
# MODELO SIMPLES DE CORES (o que vai para o E3)
# A subestacao e uma cadeia: LT -> B1 -> TR1 -> BP -> (BT) -> cargas. Duas perguntas bastam:
#   1. qual linha alimenta a B1 (LT1 = S1+D1+S2, LT2 = S3+D2+S4, as duas = paralelo)
#   2. ate onde a energia chega (cada regiao "acende" quando o caminho ate ela esta fechado)
# LT1 e LT2 sao sempre consideradas com tensao (nao ha tag de 27 nas 20 tags).
# ---------------------------------------------------------------------------
DIR_LINHAS = os.path.join(RAIZ, "emf", "linhas")
REGIAO_NO = {"LT1": "LT1", "n1a": "LT1", "n1b": "LT1", "LT2": "LT2", "n2a": "LT2", "n2b": "LT2",
             "B1": "B1", "TRp": "TR", "TRs": "TR", "BP": "BP", "BT": "BT",
             "n4": "AL1", "AL1": "AL1", "n5": "AL2", "AL2": "AL2"}
REGIOES = {  # regiao -> (propriedade de cor no XObject, o que contem)
    "LT1": ("fixo 1 (azul)", "Seta LT1 e condutores S1-D1-S2"),
    "LT2": ("fixo 2 (verde)", "Seta LT2 e condutores S3-D2-S4"),
    "B1": ("CorB1", "Barra B1 e descidas para S2, S4 e S5"),
    "TR": ("CorTR", "S5-TR1, transformador, TR1-D3"),
    "BP": ("CorBP", "Barra BP e ligacoes com D3, D6, S6 e S9"),
    "BT": ("CorBT", "Barra BT e ligacoes com D6, S7 e S8"),
    "AL1": ("CorAL1", "S6-D4, D4-Carga 1, desvio S7 e seta"),
    "AL2": ("CorAL2", "S9-D5, D5-Carga 2, desvio S8 e seta"),
}
# cor de cada XControl (propriedade Fonte): valor fixo ou propriedade do XObject
COR_EQUIP_SIMPLES = {"S1": 1, "D1": 1, "S2": 1, "S3": 2, "D2": 2, "S4": 2, "S5": "CorB1", "D3": "CorTR",
                     "D6": "CorBP", "S6": "CorBP", "S9": "CorBP", "D4": "CorAL1", "D5": "CorAL2",
                     "S7": "CorBT", "S8": "CorBT"}


def regioes_simples(f):
    """f = conjunto de equipamentos fechados -> {CorB1, CorTR, CorBP, CorBT, CorAL1, CorAL2}."""
    fonte = (1 if {"S1", "D1", "S2"} <= f else 0) + (2 if {"S3", "D2", "S4"} <= f else 0)
    tr = fonte > 0 and "S5" in f
    bp = tr and "D3" in f
    a1 = bp and {"S6", "D4"} <= f
    a2 = bp and {"S9", "D5"} <= f
    bt = bp and ("D6" in f or (a1 and "S7" in f) or (a2 and "S8" in f))
    al1 = a1 or (bt and "S7" in f)
    al2 = a2 or (bt and "S8" in f)
    c = lambda on: fonte if on else 0
    return {"CorB1": fonte, "CorTR": c(tr), "CorBP": c(bp), "CorBT": c(bt), "CorAL1": c(al1), "CorAL2": c(al2)}


def modelo_simples(f):
    """Cores por no (para desenhar) e por equipamento, no modelo simples."""
    r = regioes_simples(f)
    val = lambda v: v if isinstance(v, int) else r[v]
    reg = {"LT1": 1, "LT2": 2, "B1": r["CorB1"], "TR": r["CorTR"], "BP": r["CorBP"], "BT": r["CorBT"],
           "AL1": r["CorAL1"], "AL2": r["CorAL2"]}
    m = {no: reg[g] for no, g in REGIAO_NO.items()}
    eq = {e: val(v) for e, v in COR_EQUIP_SIMPLES.items()}
    return m, eq


def barra_com_vaos(bid, niv, y):
    vaos = sorted(x for x, yc in CRUZAMENTOS if yc == y)
    a, x0, h = [], BARRA_X0, BW[niv]
    for xc in vaos:
        a += rect(x0, y - h / 2, (xc - 4) - x0, h)
        x0 = xc + 4
    a += rect(x0, y - h / 2, BARRA_X1 - x0, h)
    return a


def geometria_regioes():
    """Geometria das 8 regioes ja na tela real (1920 x 1009): as posicoes (Y) sao escaladas por K_Y,
    as espessuras e os simbolos ficam no tamanho real em pixels (sem esticar)."""
    sy = lambda y: y * K_Y
    c = {g: [] for g in REGIOES}
    for bid, niv, y, _ in BARRAS:
        vaos = sorted(x for x, yc in CRUZAMENTOS if yc == y)
        x0, h, ys = BARRA_X0, BW[niv], sy(y)
        for xc in vaos:
            c[REGIAO_NO[bid]] += rect(x0, ys - h / 2, (xc - 4) - x0, h)
            x0 = xc + 4
        c[REGIAO_NO[bid]] += rect(x0, ys - h / 2, BARRA_X1 - x0, h)
    for _, niv, no, pts in CONDUTORES:
        c[REGIAO_NO[no]] += condutor_aneis([(x, sy(y)) for x, y in pts], CW[niv])
    for x, y, no in NOS:
        c[REGIAO_NO[no]] += circulo(x, sy(y), 6)
    for no, cx, y in SETAS:                                   # seta 32 x 24: centro acompanha a escala
        c[REGIAO_NO[no]] += deslocar(SIMB["seta_fonte_carga"].aneis, cx - 16, sy(y + 12) - 12)
    ty = sy(TR_Y + TR_H / 2) - TR_H / 2
    c["TR"] += deslocar(SIMB["trafo_primario"].aneis, X1 - TR_W // 2, ty)
    c["TR"] += deslocar(SIMB["trafo_secundario"].aneis, X1 - TR_W // 2, ty)
    return c


def escrever_linhas():
    """8 Figuras EMF em 1920 x 1009, a resolucao da TelaSinotico (sem esticar)."""
    import shutil
    for velho in ("trechos", "camadas"):
        shutil.rmtree(os.path.join(RAIZ, "emf", velho), ignore_errors=True)
    for velho in ("terminal_4px.emf", "terminal_2px.emf"):
        try:
            os.remove(os.path.join(DIR_SIMB, velho))
        except OSError:
            pass
    os.makedirs(DIR_LINHAS, exist_ok=True)
    for g, aneis in geometria_regioes().items():
        escrever_emf(os.path.join(DIR_LINHAS, "linha_" + g + ".emf"), TELA_W, TELA_H_E3, [("#000000", aneis)],
                     "Regiao " + g)


def origem_xcontrol_e3(nome):
    """Canto do XControl na tela real (1009 px): o centro do simbolo acompanha o desenho esticado."""
    tipo, cx, y, *_ = EQUIP[nome]
    w, h = (48, 48) if tipo == "secc" else (32, 32)
    return cx - w / 2, (y + h / 2) * K_Y - h / 2


def verificar_linhas_gdi(chave="4_desvio_D4"):
    """Simula a TelaSinotico (1920 x 1009): fundo esticado, as 8 linhas renderizadas pelo GDI sem
    esticar, nas cores do modelo simples, e os simbolos dos XControls nas posicoes da tabela."""
    from PIL import Image
    cen = {c[0]: c for c in CENARIOS}[chave]
    m, cores = modelo_simples(cen[2])
    base = Image.open(os.path.join(DIR_FUNDO, "fundo_limpo.emf")).convert("RGB").resize((TELA_W, TELA_H_E3))
    reg = {REGIAO_NO[n]: m[n] for n in m}
    for g in REGIOES:
        im = Image.open(os.path.join(DIR_LINHAS, "linha_" + g + ".emf"))
        assert im.size == (TELA_W - 1, TELA_H_E3 - 1), im.size     # PIL conta a borda como inclusiva
        im = im.convert("L").resize((TELA_W, TELA_H_E3))
        base.paste(Image.new("RGB", base.size, COR_FONTE[reg[g]]), (0, 0), im.point(lambda v: 255 if v < 128 else 0))
    for nome, (tipo, *_r) in EQUIP.items():
        arq = ("seccionadora_" + ("fechada" if nome in cen[2] else "aberta")) if tipo == "secc" else             ("disjuntor_" + ("fechado" if nome in cen[2] else "aberto"))
        sim = Image.open(os.path.join(DIR_SIMB, arq + ".emf")).convert("L")
        x0, y0 = origem_xcontrol_e3(nome)
        base.paste(Image.new("RGB", sim.size, COR_FONTE[cores[nome]]), (round(x0), round(y0)),
                   sim.point(lambda v: 255 if v < 128 else 0))
    caminho = os.path.join(DIR_PROTO, "verificacao_linhas_1009.png")
    base.save(caminho)
    return caminho


def main():
    for d in (DIR_SIMB, DIR_FUNDO, DIR_PROTO):
        os.makedirs(d, exist_ok=True)
    for s in SIMB.values():
        escrever_emf(os.path.join(DIR_SIMB, s.nome + ".emf"), s.w, s.h, [("#000000", s.aneis)], s.descricao)
    escrever_emf(os.path.join(DIR_FUNDO, "fundo_limpo.emf"), TELA_W, TELA_H, camadas_fundo(False), "Fundo limpo")
    escrever_emf(os.path.join(DIR_FUNDO, "fundo_unifilar.emf"), TELA_W, TELA_H, camadas_fundo(True),
                 "Fundo com unifilar desenergizado")
    escrever_linhas()
    escrever_tabela()
    for chave, titulo, fechados, lt1, lt2 in CENARIOS:
        print("tela:", tela(chave, titulo, fechados, lt1, lt2))
    print("simbolos:", folha_simbolos())
    previa_xcontrols()
    verificar_emf()
    verificar_linhas_gdi()
    print("ok")


if __name__ == "__main__":
    main()
