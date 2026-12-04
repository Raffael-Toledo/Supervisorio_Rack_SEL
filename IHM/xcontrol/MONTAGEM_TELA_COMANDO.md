# Tela indexada de comando

Ao clicar num disjuntor ou numa seccionadora do sinótico, abre um popup com:
* estado do equipamento;
* intertravamento;
* botões de abrir e fechar, com confirmação.

É **uma** tela só (`TelaComando`). Ela recebe o equipamento clicado pelo parâmetro `Arg` do `DoModal`,
como no tutorial "Tela Indexada" do E3.

Prévia dos estados: `../prototipos/comando_estados.png`, gerada por `gerador/comando_previa.py`.

---

## O que os documentos dizem (e o que isso muda no projeto)

**Níveis de operação** (Guia ECAA02A, tabela 1):

| Nível | Quem comanda | O que comanda |
|---|---|---|
| 0 | Botoeiras do painel | Todos, com intertravamento em relés |
| 1 | Relé SEL-751 | D1, D2, D3, D6 e S5 (não usado aqui) |
| 2 | RTAC SEL-2241 | Os 15, pelas saídas OUTD01 a OUTD15 (coils cl0 a cl14) |

O nível remoto é o **2**, não o 3. A troca é feita na IHM da bancada, por uma saída do RTAC (folha 0035),
e só com autorização do professor.

**Consequências para o E3:**

1. **O E3 não sabe em que nível a bancada está.**
   * Não há ponto Modbus para isso, e o chip de nível foi descartado.
   * Os botões ficam ativos sempre que o intertravamento permite. A confirmação lembra que o comando vai
     direto para o RTAC.
2. **Em Nível 2 não há intertravamento nenhum.**
   * O RTAC só repassa o comando (guia, item 6.7), e o barramento do Nível 0, com os relés de
     intertravamento, fica desligado.
   * Por isso **o E3 precisa aplicar o intertravamento**. As regras vêm das folhas de comando (conferi
     cada uma):

| Equip. | Saída (coil) | Fechar só se | Abrir só se | Folha |
|---|---|---|---|---|
| S1 | ControleS1 · cl0 | D1 aberto | D1 aberto | 0040 |
| D1 | ControleD1 · cl2 | D2 aberto (sem paralelo LT1/LT2) | livre | 0040 / 0042 |
| S2 | ControleS2 · cl1 | D1 aberto | D1 aberto | 0040 |
| S5 | ControleS5 · cl6 | D1 **e** D2 abertos | D1 **e** D2 abertos | 0043 |
| D3 | ControleD3 · cl7 | livre | livre | 0043 |

* As 5 saídas formam o caminho **LT1 → B1 → TR1 → BP**. Assim o E3 energiza e desenergiza a subestação
  até a barra principal, na sequência certa.
  * **Energizar:** S1, S2, S5 → D1 → D3.
  * **Desenergizar:** D3 → D1 → S5, S2, S1.
* **Por que o D1 só fecha com o D2 aberto:**
  * No Nível 0, o paralelismo só existe em TPPM, e a lógica de relés abre o outro disjuntor sozinha
    (folha 0042).
  * O E3 não comanda o D2, então não deixa as duas linhas em paralelo.
  * A tensão da LT1 (INC31) não está nas 20 tags, então a linha é considerada sempre energizada.
* **Simulações de defeito que caem nestes equipamentos:**
  * CH-1/1 impede fechar o D1;
  * CH-1/2 impede abrir a S5;
  * CH-2/1 impede abrir o D3.

3. **Como o RTAC trata a coil ainda não está definido.**
   * No teste do laboratório, escrever 1 mexeu o equipamento, a coil voltou a 0 sozinha e o equipamento
     **ficou** na posição nova. Depois as escritas pararam de funcionar até reiniciar.
   * Isso indica um ponto SPC **pulsado**, com algo no RTAC segurando a saída.
   * O comportamento será definido no teste da Fase B (Passo 6). Até lá, a tela escreve só pelos botões ABRIR/FECHAR, depois da confirmação.
4. **Troca para o Nível 2.** Se o RTAC não segurar a posição, cada equipamento vai para o valor da sua
   saída na troca e pode abrir com carga. Faça a troca com os disjuntores abertos. Detalhes em
   `ESTUDO_INTERTRAVAMENTOS.md`, item 5.3.

---

## Como está dividido o trabalho

* **Fase A, sem bancada (Passos 1 a 4):** monta a tela inteira, a navegação, o intertravamento e a
  confirmação.
  * Ainda não se sabe como o RTAC trata a coil: pode ser um pulso de comando, ou 1 e 0 persistentes.
  * Por isso a escrita na coil fica numa linha marcada nos botões ABRIR e FECHAR (Passo 2.3). Só ela
    muda depois do teste.
* **Fase B, no laboratório (Passo 6):** os testes da coil com o professor, que definem essa rotina.

A tela **não lê a coil** para mostrar nada. A coil pode voltar a 0 sozinha (pulso), então quem confirma o
comando é a **posição** lida nas entradas.

---

## Passo 1: XObject `Equip` (versão enxuta, 8 propriedades)

Propriedades, todas Públicas:

| Propriedade | Tipo | Para quê |
|---|---|---|
| `Nome` | String | "S2" |
| `Descricao` | String | texto do cabeçalho |
| `Disjuntor` | Booleano | True em D1…D6, False nas seccionadoras |
| `Fechado` | Booleano | ← `Driver1.<nome>.Value` |
| `Fonte` | Inteiro | a mesma cor do XControl |
| `TagComando` | String | "Driver1.ControleS2"; **vazio = sem comando** |
| `Liberado` | Booleano | a **próxima** manobra é permitida? (expressão abaixo) |
| `TxtRegra` | String | condição mostrada no popup |

**Saíram** `Esperado` (a linha "Último comando" foi tirada), `Tipo`, `TemComando`, `Saida`, `Folha`, `LiberadoFechar/Abrir` e `TxtFechar/TxtAbrir`.
* "Tem comando" é `TagComando <> ""`.
* `Liberado` passa a ser um só: o popup só oferece uma manobra por vez (abrir se está fechado, fechar se
  está aberto). Por isso a expressão já leva a posição em conta.

**As 5 instâncias com comando** (nas outras 10, `TagComando` e `TxtRegra` vazios e `Liberado` = True):

| Instância | `TagComando` | `Liberado` (expressão) | `TxtRegra` |
|---|---|---|---|
| S1 | Driver1.ControleS1 | `Not Driver1.D1.Value And Driver1.D1.Quality >= 192` | D1 aberto |
| D1 | Driver1.ControleD1 | `Driver1.D1.Value Or (Not Driver1.D2.Value And Driver1.D2.Quality >= 192)` | D2 aberto (para fechar) |
| S2 | Driver1.ControleS2 | igual à S1 | D1 aberto |
| S5 | Driver1.ControleS5 | `Not Driver1.D1.Value And Not Driver1.D2.Value And Driver1.D1.Quality >= 192 And Driver1.D2.Quality >= 192` | D1 e D2 abertos |
| D3 | Driver1.ControleD3 | `True` | (vazio) |

* No D1, `Driver1.D1.Value Or …` quer dizer: se ele está fechado, a manobra é abrir, que é livre; se está
  aberto, só fecha com o D2 aberto.
* Instâncias em `Dados`, com o nome do equipamento: `Dados.S1` … `Dados.D6`. Elas não contam no limite
  de 20 tags.

---

## Passo 2: XControl `PainelComando` (o conteúdo do popup)

Tamanho **11642 × 14817** Himetric (440 × 560 px). O layout é o de `prototipos/comando_estados.png`.

### 2.1 Propriedades

| Propriedade | Tipo | Valor |
|---|---|---|
| `Equip` | Equip | recebe o equipamento clicado |

Só essa. A confirmação é feita pela caixa de mensagem do próprio E3 (`MsgBox`), então não há grupo de
confirmação na tela.

Para encurtar, abaixo `E.` significa `PainelComando.Equip.`.

### 2.2 Objetos, de cima para baixo

Monte um bloco por vez e teste. Para testar, ponha um caminho fixo em `Equip`, por exemplo `Dados.S2`.

As expressões abaixo usam só comparações e `And`/`Or`/`Not`, que as associações do E3 aceitam. Onde o
texto muda, use **um Texto por caso** e alterne pelo `Visible`, em vez de funções.

**Cabeçalho**

| Objeto | Configuração |
|---|---|
| Figura secc. fechada | `Visible` ← `Not E.Disjuntor And E.Fechado` |
| Figura secc. aberta | `Visible` ← `Not E.Disjuntor And Not E.Fechado` |
| Figura disj. fechado | `Visible` ← `E.Disjuntor And E.Fechado` |
| Figura disj. aberto | `Visible` ← `E.Disjuntor And Not E.Fechado` |
| Texto nome | `Value` ← `E.Nome` (22 pt negrito) |
| Texto descrição | `Value` ← `E.Descricao` (12 pt, cinza) |
| Botão × | Click: `Screen.Close 0` |

As 4 Figuras ficam no mesmo lugar e têm `OverrideFillColor` por Tabela ← `E.Fonte`, com as 4 cores do
XControl.

**ESTADO** (rótulo à esquerda, valor à direita)

| Linha | Valor |
|---|---|
| Posição | Digital ← `E.Fechado`: "Fechada" / "Aberta". Vale para os dois tipos, porque é "a posição". |
| Energia | Tabela ← `E.Fonte`, no texto e na cor: 0 "Sem tensão", 1 "LT1", 2 "LT2", 3 "LT1 + LT2" |

Não há linha "Último comando": ela repetia a Posição e, sem prazo, ficava presa em "aguardando". Quem
confirma o comando é a própria Posição (e o símbolo no sinótico).

**INTERTRAVAMENTO**

| Texto | `Visible` ← | Valor |
|---|---|---|
| Regra | `E.TxtRegra <> ""` | `Value` ← `E.TxtRegra` |
| "Sem condição" | `E.TagComando <> "" And E.TxtRegra = ""` | fixo |
| "Sem comando pelo supervisório" | `E.TagComando = ""` | fixo |
| Situação (à direita) | `E.TxtRegra <> ""` | Digital ← `E.Liberado`: "atendido" / "bloqueado" (âmbar) |

**COMANDO**

| Objeto | Configuração |
|---|---|
| Botão ABRIR | `Enabled` ← `E.TagComando <> "" And E.Liberado And E.Fechado` |
| Botão FECHAR | `Enabled` ← `E.TagComando <> "" And E.Liberado And Not E.Fechado` |

* `Enabled` = False deixa o botão com o texto apagado e ele **não responde ao clique**. Assim só fica
  clicável a manobra possível: ABRIR se está fechado, FECHAR se está aberto, e só com a regra atendida.
* Sem comunicação (`Quality < 192`) os botões dos equipamentos com regra ficam desabilitados. É o
  esperado.

### 2.3 Scripts (Click dos dois botões)

Cada botão confere a regra, pergunta pela caixa de mensagem do E3, **confere de novo** (a bancada pode
ter mudado enquanto a caixa estava aberta) e só então escreve na coil.

Dentro do XControl, o equipamento é `PainelComando.Equip` (o nome da classe + a propriedade).

**FECHAR** (evento Click do botão):
```vb
Dim tag
If PainelComando.Equip.TagComando = "" Then Exit Sub
If Not PainelComando.Equip.Liberado Or PainelComando.Equip.Fechado Then Exit Sub
If MsgBox("Fechar " & PainelComando.Equip.Nome & "?" & vbCrLf & "O comando vai direto para o RTAC.", _
          vbYesNo + vbQuestion + vbDefaultButton2, "Comando") <> vbYes Then Exit Sub
If PainelComando.Equip.Liberado And Not PainelComando.Equip.Fechado Then
  Set tag = Application.GetObject(PainelComando.Equip.TagComando)
  tag.Value = True                     ' <== ESCRITA NA COIL (ajustar na Fase B)
Else
  MsgBox "A condição mudou. Comando cancelado.", vbExclamation, "Comando"
End If
```

**ABRIR** (evento Click do botão):
```vb
Dim tag
If PainelComando.Equip.TagComando = "" Then Exit Sub
If Not PainelComando.Equip.Liberado Or Not PainelComando.Equip.Fechado Then Exit Sub
If MsgBox("Abrir " & PainelComando.Equip.Nome & "?" & vbCrLf & "O comando vai direto para o RTAC.", _
          vbYesNo + vbQuestion + vbDefaultButton2, "Comando") <> vbYes Then Exit Sub
If PainelComando.Equip.Liberado And PainelComando.Equip.Fechado Then
  Set tag = Application.GetObject(PainelComando.Equip.TagComando)
  tag.Value = False                    ' <== ESCRITA NA COIL (ajustar na Fase B)
Else
  MsgBox "A condição mudou. Comando cancelado.", vbExclamation, "Comando"
End If
```

* `vbDefaultButton2` deixa o **Não** como padrão. Um Enter apertado sem querer não manda o comando.
* A segunda conferência existe porque a bancada pode mudar enquanto a caixa de confirmação está aberta.
* A escrita na coil fica numa linha marcada em cada botão. Só essas duas mudam depois do teste da
  Fase B.

---

## Passo 3: tela `TelaComando`

1. Crie uma tela com 440 × 560 px, fundo RGB(43,48,54).
2. Insira o `PainelComando` em X 0, Y 0 e chame de `Painel`.
3. Evento **OnPreShow** da tela:
   ```vb
   Sub TelaComando_OnPreShow(Arg)
     On Error Resume Next
     Item("Painel").Equip = Arg
     If Err.Number <> 0 Then MsgBox "Equipamento não encontrado: " & Arg, vbExclamation, "Comando"
   End Sub
   ```

---

## Passo 4: clique nos equipamentos (XControls `Disjuntor` e `Seccionadora`)

Não precisa refazer os XControls, só acrescentar um objeto em cada um:
* Um **retângulo transparente** `AreaClique`, cobrindo o XControl inteiro e por cima de tudo. Use
  `FillStyle` vazio, sem linha.
* No evento **Click** dele:

```vb
Application.DoModal "TelaComando", "", 1440, 366, 440, 560, "Dados." & Seccionadora.Nome, 0
```
No `Disjuntor`, troque `Seccionadora.Nome` por `Disjuntor.Nome`.

**Posição fixa:** o popup abre sempre no canto inferior direito do painel, no espaço vazio abaixo do
Resumo. Veja a simulação em `prototipos/comando_no_sinotico.png`.
* **Left/Top:** 1440 e 366 px, com 16 px de margem até a borda do painel.
* **Tamanho:** 440 × 560 px. Crie a `TelaComando` com esse tamanho (11642 × 14817 Himetric).
* **Flags = 0:** sem barra de título, sem mover e sem centralizar. Por isso a `TelaComando` tem o
  próprio botão **×** no canto superior direito, com `Click`: `Screen.Close 0`.
* **Primeiro teste:** se a janela aparecer deslocada, ajuste Left/Top pela diferença medida. O manual não
  diz se a contagem começa no canto do monitor ou da área da tela.
Os 15 equipamentos abrem o popup; os 10 sem coil mostram só estado e "sem comando".

---

## Passo 5: conferência da Fase A (sem bancada, ou com a bancada em Nível 0)

1. **Navegação:** clique em cada um dos 15 equipamentos. O popup abre sempre no mesmo canto, com nome,
   descrição, posição e energia certos.
   * Nos 10 sem coil aparece "Sem comando pelo supervisório" e os botões ficam inativos.
2. **Bloqueio:** com D1 fechado, abra a S2. ABRIR e FECHAR ficam inativos, com "Bloqueado: abra D1…".
   Com D1 aberto, o botão certo fica ativo.
3. **Confirmação:** FECHAR abre a caixa de mensagem "Fechar S2?". "Não" volta sem escrever nada. Confira
   no E3 Watch que a coil não mudou.
4. **Qualidade:** desconecte o cabo do RTAC. Os comandos ficam bloqueados (D1 com qualidade ruim).

**Teste sem bancada (coil de mentira):**
1. Crie um Tag Interno `Dados.TesteCoil` (Booleano).
2. Em `Dados.S1`, anote e **desligue** as associações de `Fechado` e `Liberado`, e troque `TagComando`
   para `Dados.TesteCoil`.
3. Mude `Fechado` e `Liberado` pelo E3 Watch e confira o popup. O "Sim" escreve no `TesteCoil`, e não
   no RTAC.
4. No fim, **volte** as duas associações e o `TagComando` = `Driver1.ControleS1`.

---

## Passo 6: Fase B, teste da coil no laboratório

Faça **com o professor**, com a bancada **sem carga**, numa seccionadora cujo disjuntor esteja aberto (por
exemplo a S2 com D1 aberto).

1. **Antes:** no AcSELerator RTAC, veja a configuração de pulso do SPC da OUTD02 (S2) e se há lógica entre a
   coil e a saída. Anote.
2. **Ative o log do driver Modbus** do E3, para ver cada escrita enviada e a resposta do RTAC.
3. **Pelo E3 Watch, escreva na `Driver1.ControleS2` e anote** o que a coil e a S2 fazem em cada passo:

   | Passo | Escrita | Coil depois | S2 depois |
   |---|---|---|---|
   | a | 1 | | |
   | b | 1 de novo | | |
   | c | 0 | | |
   | d | 1 | | |

4. **Como ler o resultado:**

   | Comportamento | Linha marcada nos botões |
   |---|---|
   | Persistente: coil fica em 1, S2 fecha; 0 abre | `tag.Value = fechar` (já está assim) |
   | Pulso: só reage à mudança (o passo b não faz nada, c e d voltam a funcionar) | `tag.Value = Not fechar` seguido de `tag.Value = fechar`, ou seja, sempre gerar a borda |
   | Pulso: 1 fecha e 0 abre, cada um pulsando | `tag.Value = fechar` (igual ao persistente) |
   | Outra coisa | me mande a tabela preenchida |

5. Depois de ajustar a rotina, repita o Passo 5 na bancada em Nível 2:
   * **manobra:** FECHAR → "Sim" → a S2 fecha e a Posição no popup muda para "Fechada";
   * **defeito:** com a CH-1 em Simulação 2, ABRIR a S5 envia o comando e a Posição continua "Fechada".

---

## Escolha das 5 saídas (decidida)

As 5 coils são **S1, D1, S2, S5 e D3**, o caminho LT1 → BP. Ficaram de fora as cargas (S6, D4, S9, D5),
o desvio pela BT (S7, S8, D6) e a LT2.
* No Nível 2, esses equipamentos ficam com o valor que o RTAC tiver na saída.
* Para alimentar uma carga, eles precisam já estar fechados.

O popup é genérico. Trocar quais equipamentos têm comando é só mudar `TagComando`, `Liberado` e
`TxtRegra` nas instâncias. As regras dos 15 estão em
`ESTUDO_INTERTRAVAMENTOS.md`.
