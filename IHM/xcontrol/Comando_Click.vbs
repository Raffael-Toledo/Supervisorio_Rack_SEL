' ==========================================================================
' Comando por caixas de mensagem do E3 (sem tela indexada)
' Evento Click da AreaClique, dentro do XControl Seccionadora.
' No XControl Disjuntor, cole o mesmo texto e troque Seccionadora.Nome por Disjuntor.Nome.
'
' 1a caixa: estado + "Deseja FECHAR/ABRIR?"   2a caixa: confirmacao.
' Le Dados.<nome> (instancia Equip) e Driver1.<nome> (posicao e qualidade).
' ==========================================================================
Dim nome, eq, pos, tag, fechar, acao, txtPos, txtEnergia, msg

nome = Seccionadora.Nome
On Error Resume Next
Set eq = Application.GetObject("Dados." & nome)
Set pos = Application.GetObject("Driver1." & nome)
If Err.Number <> 0 Then
  MsgBox "Equipamento " & nome & " não encontrado em Dados ou Driver1.", vbExclamation, "Comando"
  Exit Sub
End If
On Error GoTo 0

' ---- estado ----
If pos.Quality < 192 Then
  txtPos = "desconhecida (sem comunicação)"
ElseIf eq.Fechado Then
  txtPos = "Fechada"
Else
  txtPos = "Aberta"
End If
Select Case eq.Fonte
  Case 1: txtEnergia = "LT1"
  Case 2: txtEnergia = "LT2"
  Case 3: txtEnergia = "LT1 + LT2"
  Case Else: txtEnergia = "Sem tensão"
End Select
msg = nome & " - " & eq.Descricao & vbCrLf & vbCrLf & _
      "Posição: " & txtPos & vbCrLf & _
      "Energia: " & txtEnergia

' ---- sem comando: so informa ----
If eq.TagComando = "" Then
  MsgBox msg & vbCrLf & vbCrLf & "Sem comando pelo supervisório.", vbInformation, nome
  Exit Sub
End If

fechar = Not eq.Fechado
If fechar Then acao = "FECHAR" Else acao = "ABRIR"
If eq.TxtRegra <> "" Then msg = msg & vbCrLf & "Condição: " & eq.TxtRegra

' ---- bloqueios ----
If pos.Quality < 192 Then
  MsgBox msg & vbCrLf & vbCrLf & "Sem comunicação com o RTAC. Comando bloqueado.", vbExclamation, nome
  Exit Sub
End If
If Not eq.Liberado Then
  MsgBox msg & vbCrLf & vbCrLf & acao & " bloqueado: a condição não está atendida.", vbExclamation, nome
  Exit Sub
End If

' ---- 1a caixa: escolha ----
If MsgBox(msg & vbCrLf & vbCrLf & "Deseja " & acao & " " & nome & "?", _
          vbYesNo + vbQuestion + vbDefaultButton2, nome) <> vbYes Then Exit Sub

' ---- 2a caixa: confirmacao ----
If MsgBox("Confirma " & acao & " " & nome & "?" & vbCrLf & vbCrLf & _
          "O comando vai direto para o RTAC, sem o intertravamento do painel.", _
          vbYesNo + vbExclamation + vbDefaultButton2, "Confirmar comando") <> vbYes Then Exit Sub

' ---- confere de novo (a bancada pode ter mudado com as caixas abertas) ----
If pos.Quality < 192 Or Not eq.Liberado Or eq.Fechado = fechar Then
  MsgBox "A situação mudou. Comando cancelado.", vbExclamation, nome
  Exit Sub
End If

' ---- envia ----
On Error Resume Next
Set tag = Application.GetObject(eq.TagComando)
tag.Value = fechar                       ' <== ESCRITA NA COIL (ajustar depois do teste da coil)
If Err.Number <> 0 Then MsgBox "Falha ao enviar o comando: " & Err.Description, vbCritical, nome
