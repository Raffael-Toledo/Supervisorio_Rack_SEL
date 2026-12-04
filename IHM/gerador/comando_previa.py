# -*- coding: utf-8 -*-
"""Previa da tela indexada de comando (popup aberto ao clicar num equipamento).

    python gerador/comando_previa.py  ->  prototipos/comando_*.png e prototipos/comando_estados.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerar_ihm as G  # noqa: E402
from gerar_ihm import P, txt, pintar, rect, ret_arred, _orient, deslocar, SIMB, COR_FONTE  # noqa: E402

# Equipamentos com saida (coil) nas 20 tags: o caminho LT1 -> BP (S1, D1, S2, S5, D3).
# fechar/abrir = disjuntores que precisam estar ABERTOS para a manobra (folhas 0040, 0042, 0043).
# D1 so fecha com D2 aberto: sem a logica TPPM (Nivel 0) o E3 nao pode deixar LT1 e LT2 em paralelo.
COMANDAVEIS = {
    "S1": dict(tag="ControleS1", end="cl0", fechar=["D1"], abrir=["D1"], folha="0040"),
    "D1": dict(tag="ControleD1", end="cl2", fechar=["D2"], abrir=[], folha="0040 / 0042"),
    "S2": dict(tag="ControleS2", end="cl1", fechar=["D1"], abrir=["D1"], folha="0040"),
    "S5": dict(tag="ControleS5", end="cl6", fechar=["D1", "D2"], abrir=["D1", "D2"], folha="0043"),
    "D3": dict(tag="ControleD3", end="cl7", fechar=[], abrir=[], folha="0043"),
}
DESCR = {
    "S1": "Seccionadora · LT1, lado da linha", "D1": "Disjuntor · LT1",
    "S2": "Seccionadora · LT1, lado da barra B1", "S3": "Seccionadora · LT2, lado da linha",
    "D2": "Disjuntor · LT2", "S4": "Seccionadora · LT2, lado da barra B1",
    "S5": "Seccionadora · primário do TR1", "D3": "Disjuntor · secundário do TR1",
    "D6": "Disjuntor · interligação BP / BT", "S6": "Seccionadora · AL1, lado da BP",
    "D4": "Disjuntor · AL1", "S7": "Seccionadora · desvio do D4 pela BT",
    "S9": "Seccionadora · AL2, lado da BP", "D5": "Disjuntor · AL2",
    "S8": "Seccionadora · desvio do D5 pela BT",
}
NOME_FONTE = {0: "Sem tensão", 1: "LT1", 2: "LT2", 3: "LT1 + LT2"}

W, H = 440, 560
ECO = P["p2"]          # ambar: unica cor de "atencao" usada no popup


def caixa(x, y, w, h, r, cor_borda, cor_fundo=None):
    camadas = [(cor_borda, [_orient(ret_arred(x, y, w, h, r), True)])]
    if cor_fundo:
        camadas.append((cor_fundo, [_orient(ret_arred(x + 1, y + 1, w - 2, h - 2, max(r - 1, 1)), True)]))
    return camadas


def secao(ax, y, titulo):
    pintar(ax, [(P["texto3"], rect(24, y - 10, 16, 2))])
    txt(ax, 24, y + 6, titulo, P["texto2"], 11, "semibold")
    return y + 32


def linha(ax, y, rot, val, cor=None, peso="semibold", marca=None, fim=True):
    txt(ax, 24, y, rot, P["texto2"], 13)
    xv = W - 24
    if marca:                                     # pequeno indicador antes do valor (forma + cor)
        cor_m, forma = marca
        xv_m = xv - 7.6 * len(val) - 14
        if forma == "ponto":
            pintar(ax, [(cor_m, G.circulo(xv_m, y, 5))])
        elif forma == "triangulo":
            pintar(ax, [(cor_m, G.poligono([(xv_m - 6, y + 5), (xv_m + 6, y + 5), (xv_m, y - 6)]))])
    txt(ax, xv, y, val, cor or P["texto"], 13, peso, "right")
    if fim:
        pintar(ax, [(P["borda"], rect(24, y + 16, W - 48, 1))])
    return y + 34


def botao(ax, x, y, w, h, rotulo, estilo):
    """estilo: 'ativo' (cinza claro), 'primario' (branco, acao confirmada), 'contorno', 'inativo'."""
    if estilo == "primario":
        pintar(ax, caixa(x, y, w, h, 6, P["texto"], P["texto"]))
        cor = P["cabecalho"]
    elif estilo == "ativo":
        pintar(ax, caixa(x, y, w, h, 6, "#4A525C", "#3A4149"))
        cor = P["texto"]
    elif estilo == "contorno":
        pintar(ax, caixa(x, y, w, h, 6, "#4A525C", P["painel"]))
        cor = P["texto"]
    else:
        pintar(ax, caixa(x, y, w, h, 6, P["borda"], P["painel"]))
        cor = P["texto3"]
    txt(ax, x + w / 2, y + h / 2 + 1, rotulo, cor, 13, "bold", "center")


def popup(ax, ox, oy, nome, fechados, fonte, nivel2, pendente=None):
    """Desenha o popup com canto em (ox, oy)."""
    ax_off = (ox, oy)
    import matplotlib.transforms as mt
    tr = mt.Affine2D().translate(ox, oy) + ax.transData
    # truque: desenha em coordenadas locais deslocando tudo
    n0 = len(ax.patches)
    t0 = len(ax.texts)
    tipo = G.EQUIP[nome][0]
    fechado = nome in fechados
    cmd = COMANDAVEIS.get(nome)

    pintar(ax, caixa(0, 0, W, H, 10, "#4A525C", P["painel"]))
    pintar(ax, [(P["cabecalho"], [_orient(ret_arred(1, 1, W - 2, 78, 9), True)]),
                (P["cabecalho"], rect(1, 40, W - 2, 39)), (P["borda"], rect(1, 79, W - 2, 1))])
    # cabecalho: simbolo na cor da fonte, nome e descricao
    base = ("seccionadora_" + ("fechada" if fechado else "aberta")) if tipo == "secc" else \
        ("disjuntor_" + ("fechado" if fechado else "aberto"))
    sw = 48 if tipo == "secc" else 32
    pintar(ax, [(COR_FONTE[fonte], deslocar(SIMB[base].aneis, 20 + (48 - sw) / 2, 16 + (48 - sw) / 2))])
    txt(ax, 84, 30, nome, P["texto"], 22, "bold")
    pintar(ax, caixa(W - 56, 22, 34, 34, 6, "#4A525C", P["cabecalho"]))     # fechar a janela (sem barra de titulo)
    txt(ax, W - 39, 39, "×", P["texto2"], 22, "normal", "center")
    txt(ax, 84, 56, DESCR[nome], P["texto2"], 12)

    y = secao(ax, 112, "ESTADO")
    y = linha(ax, y, "Posição", "Fechada" if fechado else "Aberta")      # "a posicao": vale para os dois tipos
    y = linha(ax, y, "Energia", NOME_FONTE[fonte], COR_FONTE[fonte] if fonte else P["texto2"],
              marca=(COR_FONTE[fonte], "ponto"))
    if not cmd:
        y = linha(ax, y, "Comando", "fora das 20 tags", P["texto3"], "normal", fim=False)
    y = secao(ax, y + 28, "INTERTRAVAMENTO")
    regra = (cmd["abrir"] if fechado else cmd["fechar"]) if cmd else []
    acao = "abrir" if fechado else "fechar"
    if cmd and regra:
        for d in regra:
            ok = d not in fechados
            y = linha(ax, y, d + " aberto para " + acao, "atendido" if ok else d + " fechado",
                      P["texto"] if ok else ECO, marca=None if ok else (ECO, "triangulo"))
        txt(ax, 24, y - 4, "Folha " + cmd["folha"] + " · no comando remoto quem aplica é o E3", P["texto3"], 11)
        y += 24
    elif cmd:
        y = linha(ax, y, "Para " + acao, "sem condição", P["texto"], fim=False)
        txt(ax, 24, y - 4, "Folha " + cmd["folha"], P["texto3"], 11)
        y += 24
    else:
        txt(ax, 24, y, "Sem comando pelo supervisório nesta configuração.", P["texto3"], 12)
        y += 30

    y = secao(ax, y + 16, "COMANDO")
    if not cmd:
        txt(ax, 24, y + 4, "Este equipamento só é operado pelo painel.", P["texto2"], 12)
    elif not nivel2:
        botao(ax, 24, y - 6, 188, 44, "ABRIR", "inativo")
        botao(ax, 228, y - 6, 188, 44, "FECHAR", "inativo")
        txt(ax, 24, y + 60, "Bancada em Nível 0: opere pelas botoeiras do painel.", P["texto2"], 12)
    elif pendente:
        pintar(ax, caixa(24, y - 10, W - 48, 100, 8, "#4A525C", "#30363D"))
        txt(ax, 40, y + 14, "Confirmar " + ("fechamento" if pendente == "fechar" else "abertura") + "?",
            P["texto"], 15, "bold")
        txt(ax, 40, y + 36, "O comando vai direto para o RTAC.", P["texto2"], 12)
        botao(ax, 40, y + 52, 120, 30, "Confirmar", "primario")
        botao(ax, 172, y + 52, 120, 30, "Cancelar", "contorno")
    else:
        liberado = all(d not in fechados for d in regra)
        botao(ax, 24, y - 6, 188, 44, "ABRIR", "ativo" if liberado and fechado else "inativo")
        botao(ax, 228, y - 6, 188, 44, "FECHAR", "ativo" if liberado and not fechado else "inativo")
        if not liberado:
            abrir = " e ".join(d for d in regra if d in fechados)
            txt(ax, 24, y + 60, "Bloqueado: abra " + abrir + " antes de manobrar " + nome + ".", ECO, 12)
        else:
            txt(ax, 24, y + 60, "O E3 pede confirmação antes de enviar.", P["texto3"], 12)

    # rodape do popup
    pintar(ax, [(P["borda"], rect(1, H - 44, W - 2, 1))])
    txt(ax, 24, H - 22, "Comando via RTAC SEL-2241 · Modbus", P["texto3"], 11)

    for art in ax.patches[n0:]:
        art.set_transform(tr)
    for art in ax.texts[t0:]:
        art.set_transform(tr)


ESTADOS = [
    ("b_liberado", "S2 · liberado", "S2", dict(nivel2=True)),
    ("d_bloqueado", "S2 · bloqueado pelo D1", "S2", dict(nivel2=True)),
    ("g_d1_paralelo", "D1 · bloqueado pelo D2", "D1", dict(nivel2=True)),
    ("e_sem_comando", "D4 · sem saída nas 20 tags", "D4", dict(nivel2=True)),
]


def main():
    base_fech = set(G.EQUIP) - {"D2", "S7", "S8", "D6"}           # cenario normal
    m = G.propagar(base_fech)
    cenario = {
        "b_liberado": base_fech - {"S2", "D1"},
        "c_confirmar": base_fech - {"S2", "D1"},
        "d_bloqueado": base_fech - {"S2"},
        "g_d1_paralelo": (base_fech - {"D1"}) | {"D2"},
        "e_sem_comando": base_fech,
    }
    gap, marg = 32, 32
    CW, CH = marg * 2 + len(ESTADOS) * W + (len(ESTADOS) - 1) * gap, H + 2 * marg + 40
    figc, axc = G.novo_canvas(CW, CH)
    pintar(axc, [(P["fundo"], rect(0, 0, CW, CH))])
    for k, (chave, titulo, nome, kw) in enumerate(ESTADOS):
        fech = cenario[chave]
        mm = G.propagar(fech)
        a, b = G.EQUIP[nome][3], G.EQUIP[nome][4]
        fonte = mm[a] or mm[b]
        x = marg + k * (W + gap)
        txt(axc, x, marg + 8, titulo, P["texto2"], 13, "semibold")
        popup(axc, x, marg + 32, nome, fech, fonte, **kw)
        fig, ax = G.novo_canvas(W, H)
        pintar(ax, [(P["fundo"], rect(0, 0, W, H))])
        popup(ax, 0, 0, nome, fech, fonte, **kw)
        G.salvar(fig, os.path.join(G.DIR_PROTO, "comando_" + chave + ".png"))
    G.salvar(figc, os.path.join(G.DIR_PROTO, "comando_estados.png"))
    no_sinotico(cenario["b_liberado"])
    print("ok")


# posicao fixa do popup na TelaSinotico (1920 x 1009): canto inferior direito do painel, margem de 16 px
POP_LEFT = G.PAINEL[0] + G.PAINEL[2] - 16 - W
POP_TOP = round((G.PAINEL[1] + G.PAINEL[3]) * G.K_Y) - 16 - H


def no_sinotico(fech):
    """Sinotico esticado para 1009 px com o popup da S2 aberto na posicao fixa."""
    from PIL import Image, ImageFilter
    tmp = G.tela("_tmp_popup", "Comando da S2 aberto no canto inferior direito", fech, True, True)
    base = Image.open(tmp).convert("RGB").resize((G.TELA_W, G.TELA_H_E3), Image.LANCZOS)
    os.remove(tmp)
    pop = Image.open(os.path.join(G.DIR_PROTO, "comando_b_liberado.png")).convert("RGB")
    sombra = Image.new("L", base.size, 0)
    sombra.paste(150, (POP_LEFT + 4, POP_TOP + 8, POP_LEFT + W + 4, POP_TOP + H + 8))
    sombra = sombra.filter(ImageFilter.GaussianBlur(10))
    base.paste(Image.new("RGB", base.size, (0, 0, 0)), (0, 0), sombra)
    base.paste(pop, (POP_LEFT, POP_TOP))
    base.save(os.path.join(G.DIR_PROTO, "comando_no_sinotico.png"))
    print("popup em Left", POP_LEFT, "Top", POP_TOP)


if __name__ == "__main__":
    main()
