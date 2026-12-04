' ==========================================================================
' Topologia - evento Recalcular (periodico, 200 ms) na instancia Dados.Topologia1
' Gerado por gerador/topologia_vbs.py. Nao edite a mao.
'
' Cor: 0 = sem tensao, 1 = LT1, 2 = LT2, 3 = paralelo.
' 1) Qual linha chega na B1: LT1 = S1+D1+S2 fechados, LT2 = S3+D2+S4 fechados.
' 2) Ate onde chega: cada regiao acende quando o caminho ate ela esta fechado.
' Tag sem qualidade (Null/Empty/texto) conta como ABERTO.
' ==========================================================================
Dim e, k, f, i, c, v, t, tr, bp, a1, a2, bt, al1, al2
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
t = Array("Sem tens" & ChrW(227) & "o", "LT1", "LT2", "LT1 + LT2 em paralelo")
If TxtFonte <> t(c) Then TxtFonte = t(c)
t = "Sem tens" & ChrW(227) & "o"
If al1 Then t = "Alimentada"
If TxtCarga1 <> t Then TxtCarga1 = t
t = "Sem tens" & ChrW(227) & "o"
If al2 Then t = "Alimentada"
If TxtCarga2 <> t Then TxtCarga2 = t
t = "Livre"
If bt Then t = "Em uso"
If TxtBT <> t Then TxtBT = t
