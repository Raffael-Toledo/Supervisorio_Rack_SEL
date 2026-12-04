# -*- coding: utf-8 -*-
"""Gera o script do XObject Topologia (modelo simples) e testa contra regioes_simples() do gerar_ihm.py.

    python gerador/topologia_vbs.py            -> grava xcontrol/Topologia_Recalcular.vbs e instancias_tela.csv
    python gerador/topologia_vbs.py --testar   -> idem + roda o script no cscript nas 32768 combinacoes

O texto testado no cscript e exatamente o texto do .vbs que vai para o E3 (ASCII puro).
"""
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerar_ihm as G  # noqa: E402

NL = chr(13) + chr(10)
DIR_XC = os.path.join(G.RAIZ, "xcontrol")
SERVIDOR, INSTANCIA, XOBJ = "Dados", "Topologia1", "Topologia"
ENTRADAS = ["S1", "D1", "S2", "S3", "D2", "S4", "S5", "D3", "D6", "S6", "D4", "S7", "S9", "D5", "S8"]
CORES = ["CorB1", "CorTR", "CorBP", "CorBT", "CorAL1", "CorAL2"]
TEXTOS = ["TxtFonte", "TxtCarga1", "TxtCarga2", "TxtBT"]
TXT_FONTE = ["Sem tensão", "LT1", "LT2", "LT1 + LT2 em paralelo"]


def vbs_str(s):
    """Literal VBScript em ASCII puro (acentos via ChrW)."""
    partes, buf = [], ""
    for ch in s:
        if ord(ch) < 128:
            buf += ch
        else:
            if buf:
                partes.append('"' + buf + '"')
                buf = ""
            partes.append("ChrW(%d)" % ord(ch))
    if buf or not partes:
        partes.append('"' + buf + '"')
    return " & ".join(partes)


def esperado(fechados):
    r = G.regioes_simples(fechados)
    cores = [r[c] for c in CORES]
    txt = [TXT_FONTE[r["CorB1"]],
           "Alimentada" if r["CorAL1"] else "Sem tensão",
           "Alimentada" if r["CorAL2"] else "Sem tensão",
           "Em uso" if r["CorBT"] else "Livre"]
    return cores, txt


def gerar_vbs():
    L = """' ==========================================================================
' Topologia - evento Recalcular (periodico, 200 ms) na instancia Dados.Topologia1
' Gerado por gerador/topologia_vbs.py. Nao edite a mao.
'
' Cor: 0 = sem tensao, 1 = LT1, 2 = LT2, 3 = paralelo.
' 1) Qual linha chega na B1: LT1 = S1+D1+S2 fechados, LT2 = S3+D2+S4 fechados.
' 2) Ate onde chega: cada regiao acende quando o caminho ate ela esta fechado.
' Tag sem qualidade (Null/Empty/texto) conta como ABERTO.
' ==========================================================================
Dim e, k, f, tr, bp, a1, a2, bt, al1, al2
Set f = CreateObject("Scripting.Dictionary")
e = Array(S1, D1, S2, S3, D2, S4, S5, D3, D6, S6, D4, S7, S9, D5, S8)
k = Array("S1", "D1", "S2", "S3", "D2", "S4", "S5", "D3", "D6", "S6", "D4", "S7", "S9", "D5", "S8")
For i = 0 To 14
  f(k(i)) = False
  If IsNumeric(e(i)) Then f(k(i)) = (CDbl(e(i)) <> 0)
Next

' qual linha alimenta a B1
c = 0
If f("S1") And f("D1") And f("S2") Then c = c + 1
If f("S3") And f("D2") And f("S4") Then c = c + 2

' ate onde a energia chega
tr = (c > 0) And f("S5")
bp = tr And f("D3")
a1 = bp And f("S6") And f("D4")
a2 = bp And f("S9") And f("D5")
bt = bp And (f("D6") Or (a1 And f("S7")) Or (a2 And f("S8")))
al1 = a1 Or (bt And f("S7"))
al2 = a2 Or (bt And f("S8"))

' saidas (so grava quando muda)
If CorB1 <> c Then CorB1 = c
v = 0 : If tr Then v = c
If CorTR <> v Then CorTR = v
v = 0 : If bp Then v = c
If CorBP <> v Then CorBP = v
v = 0 : If bt Then v = c
If CorBT <> v Then CorBT = v
v = 0 : If al1 Then v = c
If CorAL1 <> v Then CorAL1 = v
v = 0 : If al2 Then v = c
If CorAL2 <> v Then CorAL2 = v

' textos do resumo
""".replace("Dim e, k, f,", "Dim e, k, f, i, c, v, t,").splitlines()
    L += ["t = Array(" + ", ".join(vbs_str(x) for x in TXT_FONTE) + ")",
          "If TxtFonte <> t(c) Then TxtFonte = t(c)",
          "t = " + vbs_str("Sem tensão"),
          'If al1 Then t = "Alimentada"',
          "If TxtCarga1 <> t Then TxtCarga1 = t",
          "t = " + vbs_str("Sem tensão"),
          'If al2 Then t = "Alimentada"',
          "If TxtCarga2 <> t Then TxtCarga2 = t",
          't = "Livre"',
          'If bt Then t = "Em uso"',
          "If TxtBT <> t Then TxtBT = t"]
    texto = NL.join(L) + NL
    assert all(ord(ch) < 128 for ch in texto)
    with open(os.path.join(DIR_XC, XOBJ + "_Recalcular.vbs"), "w", encoding="ascii", newline="") as fh:
        fh.write(texto)
    return texto


def escrever_csv():
    """Instancias dos XControls (tamanho original) com as associacoes Fechado e Fonte."""
    L = ["ObjectType;Name;X;Y;Width;Height;Nome;Fonte;Source"]
    hm = lambda v: round(v * G.HIMETRIC_POR_PX)
    for nome, (tipo, *_r) in G.EQUIP.items():
        x0, y0 = G.origem_xcontrol_e3(nome)
        cls = "Seccionadora" if tipo == "secc" else "Disjuntor"     # nomes dos XControls ja montados
        c = G.XC["X" + cls]
        v = G.COR_EQUIP_SIMPLES[nome]
        fixo = v if isinstance(v, int) else 0
        L.append(f"{cls};{nome};{hm(x0)};{hm(y0)};{hm(c['W'])};{hm(c['H'])};{nome};{fixo};")
    for nome in G.EQUIP:
        L.append(f"AgSimple;{nome}.Links.Fechado;;;;;;;Driver1.{nome}.Value")
        v = G.COR_EQUIP_SIMPLES[nome]
        if not isinstance(v, int):
            L.append(f"AgSimple;{nome}.Links.Fonte;;;;;;;{SERVIDOR}.{INSTANCIA}.{v}")
    with open(os.path.join(DIR_XC, "instancias_tela.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        fh.write(NL.join(L) + NL)


def testar(texto):
    props = ENTRADAS + CORES + TEXTOS
    corpo = NL.join("    " + l for l in texto.split(NL))
    atrib = NL.join(
        f"    If (c And {1 << i}) <> 0 Then o.{e} = sim((c + {i}) Mod 4) Else o.{e} = nao((c + {i}) Mod 5)"
        for i, e in enumerate(ENTRADAS))
    init = NL.join([f"o.{p} = 0" for p in CORES] + [f'o.{p} = ""' for p in TEXTOS])
    harness = f"""Class T
  Public {", ".join(props)}
  Public Sub Recalcular()
{corpo}
  End Sub
End Class
Dim o, c, s, sim, nao
Set o = New T
{init}
sim = Array(True, -1, 1, "1")
nao = Array(False, 0, Null, Empty, "abc")
For c = 0 To 32767
{atrib}
  o.Recalcular
  s = c & ";" & {' & ";" & '.join("o." + p for p in CORES + TEXTOS)}
  WScript.StdOut.WriteLine s
Next
"""
    arq = os.path.join(tempfile.mkdtemp(), "teste.vbs")
    with open(arq, "w", encoding="ascii", newline="") as fh:
        fh.write(harness)
    r = subprocess.run(["cscript", "//U", "//nologo", arq], capture_output=True)
    if r.returncode != 0:
        print(r.stdout.decode("utf-16-le", "replace")[-500:], r.stderr.decode("utf-16-le", "replace"))
        raise SystemExit("cscript falhou")
    linhas = r.stdout.decode("utf-16-le").splitlines()
    assert len(linhas) == 32768, len(linhas)
    erros = 0
    for ln in linhas:
        cp = ln.split(";")
        c = int(cp[0])
        cores, txt = esperado({e for i, e in enumerate(ENTRADAS) if c >> i & 1})
        if [int(v) for v in cp[1:7]] != cores or cp[7:] != txt:
            erros += 1
            if erros <= 5:
                print("DIVERGE", c, cp[1:], cores, txt)
    print(f"casos: {len(linhas)}  divergencias: {erros}")
    return erros == 0


if __name__ == "__main__":
    t = gerar_vbs()
    escrever_csv()
    print("vbs e csv gravados")
    if "--testar" in sys.argv:
        raise SystemExit(0 if testar(t) else 1)
