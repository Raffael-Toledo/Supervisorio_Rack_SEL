# Comando dos equipamentos (caixas de mensagem do E3)

Ao clicar num disjuntor ou numa seccionadora do sinótico, o E3 mostra **duas caixas de mensagem**:
1. o estado do equipamento (posição, energia, condição de intertravamento) e a pergunta "Deseja
   FECHAR/ABRIR?";
2. a confirmação do comando.

Não há tela de comando: tudo fica num script só, no clique do XControl (`Comando_Click.vbs`).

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

* **Fase A, sem bancada (Passos 1 a 3):** instâncias, script do clique, intertravamento e confirmação.
  * Ainda não se sabe como o RTAC trata a coil: pode ser um pulso de comando, ou 1 e 0 persistentes.
  * Por isso a escrita na coil fica numa linha marcada no script do clique (Passo 2). Só ela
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
| `TxtRegra` | String | condição mostrada na caixa de mensagem |

**Saíram** `Esperado` (a linha "Último comando" foi tirada), `Tipo`, `TemComando`, `Saida`, `Folha`, `LiberadoFechar/Abrir` e `TxtFechar/TxtAbrir`.
* "Tem comando" é `TagComando <> ""`.
* `Liberado` passa a ser um só: a caixa só oferece uma manobra por vez (abrir se está fechado, fechar se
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

## Passo 2: script do clique (no lugar da tela indexada)

**Mudança de plano:** a tela indexada (`TelaComando` + `PainelComando`) falhou no teste do painel e foi
trocada por **duas caixas de mensagem do próprio E3**. Não há tela nova nem `DoModal`.

* **1ª caixa:** nome, descrição, posição, energia e condição, e a pergunta "Deseja FECHAR S1?" (ou ABRIR).
* **2ª caixa:** "Confirma FECHAR S1? O comando vai direto para o RTAC…".
* Nas duas, o botão padrão é **Não**. Um Enter sem querer não manda nada.

| Situação | O que aparece |
|---|---|
| Equipamento sem comando (os 10 sem coil) | Só a caixa de informação, com "Sem comando pelo supervisório". |
| Sem comunicação (`Quality < 192`) | Posição "desconhecida" e "Comando bloqueado". |
| Condição não atendida (`Liberado` = False) | "FECHAR bloqueado: a condição não está atendida". |
| Liberado | 1ª caixa → Sim → 2ª caixa → Sim → confere tudo de novo → escreve na coil. |

**Onde colar:** evento **Click** da `AreaClique` (o retângulo transparente por cima do XControl):
* no XControl `Seccionadora`: todo o conteúdo de `Comando_Click.vbs`, apagando o `DoModal` que estava lá;
* no XControl `Disjuntor`: o mesmo texto, trocando a linha `nome = Seccionadora.Nome` por
  `nome = Disjuntor.Nome`.

Os dados vêm de `Dados.<nome>` (Passo 1) e de `Driver1.<nome>` (posição e qualidade). Nada mais muda.

**Pode apagar** do projeto, porque não são mais usados: a tela `TelaComando` e o XControl `PainelComando`.
O XObject `Equip` e as 15 instâncias **continuam**.

O script foi testado fora do E3 (cscript, com objetos simulados) em 7 casos: fechar, abrir, "Não" na 1ª
caixa, "Não" na 2ª, bloqueado, sem comunicação e sem comando. Nos 7, a coil só foi escrita quando devia.

---

## Passo 3: conferência sem a bancada

**Coil de mentira:**
1. Crie um Tag Interno `Dados.TesteCoil` (Booleano).
2. Em `Dados.S1`, anote e **desligue** as associações de `Fechado` e `Liberado`, e troque `TagComando`
   para `Dados.TesteCoil`.
3. A qualidade vem de `Driver1.S1`, então este teste precisa do **driver comunicando** (bancada em
   Nível 0, só lendo). Sem driver, faça só o item 5.
4. Mude `Fechado` e `Liberado` pelo E3 Watch e confira:

| # | Ajuste | Clique na S1 | Esperado |
|---|---|---|---|
| 1 | Fechado = False, Liberado = True | Sim, Sim | `TesteCoil` = True |
| 2 | Fechado = True, Liberado = True | Sim, Sim | `TesteCoil` = False |
| 3 | (qualquer) | Não na 1ª ou na 2ª | `TesteCoil` não muda |
| 4 | Liberado = False | — | "bloqueado", sem perguntar |

5. **Sem driver nenhum:** clique na D4 (deve aparecer "Sem comando pelo supervisório") e na S1 (deve
   aparecer "sem comunicação" e "Comando bloqueado"). Isso já confere o caminho do script.
6. No fim, **volte** as associações de `Dados.S1` e `TagComando` = `Driver1.ControleS1`.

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

   | Comportamento | Linha marcada no `Comando_Click.vbs` |
   |---|---|
   | Persistente: coil fica em 1, S2 fecha; 0 abre | `tag.Value = fechar` (já está assim) |
   | Pulso: só reage à mudança (o passo b não faz nada, c e d voltam a funcionar) | `tag.Value = Not fechar` seguido de `tag.Value = fechar`, ou seja, sempre gerar a borda |
   | Pulso: 1 fecha e 0 abre, cada um pulsando | `tag.Value = fechar` (igual ao persistente) |
   | Outra coisa | me mande a tabela preenchida |

5. Depois de ajustar a rotina, repita o Passo 3 na bancada em Nível 2:
   * **manobra:** FECHAR → "Sim" → a S2 fecha no sinótico;
   * **defeito:** com a CH-1 em Simulação 2, ABRIR a S5 envia o comando e a S5 continua fechada no sinótico.

---

## Escolha das 5 saídas (decidida)

As 5 coils são **S1, D1, S2, S5 e D3**, o caminho LT1 → BP. Ficaram de fora as cargas (S6, D4, S9, D5),
o desvio pela BT (S7, S8, D6) e a LT2.
* No Nível 2, esses equipamentos ficam com o valor que o RTAC tiver na saída.
* Para alimentar uma carga, eles precisam já estar fechados.

O script é genérico. Trocar quais equipamentos têm comando é só mudar `TagComando`, `Liberado` e
`TxtRegra` nas instâncias. As regras dos 15 estão em
`ESTUDO_INTERTRAVAMENTOS.md`.
