# Montagem dos XControls `XDisjuntor` e `XSeccionadora`

O arquivo `.lib` do E3 é binário e o E3 Studio não aceita automação externa. Por isso os dois XControls
precisam ser criados por você no Studio, seguindo esta folha. Eles **não usam script nem expressão**: só
associações simples, digitais e por tabela, que é o caminho mostrado no tutorial oficial do E3 (exercício
"Tanque").

Prévia dos estados: `../prototipos/xcontrols_estados.png`.

---

## Passo 0: teste do vazado (faça antes de tudo)

1. Numa tela qualquer, insira uma **Figura** com `emf/simbolos/disjuntor_aberto.emf`.
2. Configure `OverrideFillMode = 2` (SolidFill) e `OverrideFillColor` = azul.
3. **Resultado esperado:** um quadrado azul **vazado**, com o fundo aparecendo por dentro.
   * Se o interior ficar preenchido, o E3 está preenchendo o furo e o disjuntor aberto pareceria
     fechado. Nesse caso, me avise antes de continuar.
4. Repita com `seccionadora_aberta.emf` para ver se a lâmina inclinada fica nítida.

---

## Passo 1: biblioteca e recursos

1. Menu **Arquivo → Novo Projeto → Biblioteca de componentes do Elipse E3**, com o nome `SE_Lab.lib`, na
   pasta do projeto.
2. No Organizer, clique com o botão direito em **Recursos** e escolha **Inserir Recurso em → SE_Lab.lib**.
   Adicione os 15 arquivos de `IHM/emf/simbolos/`.
   * Assim os EMF viajam dentro da biblioteca e não dependem de caminho no disco do PC do laboratório.
   * Ao preencher `Filename` das Figuras, escolha o arquivo **pelo diálogo**, para o Studio gravar o
     caminho de recurso correto.

Unidades: o E3 usa Himetric (1 px = 26,4583). Todos os valores abaixo já estão convertidos. Digite-os na
Janela de Propriedades (Alt+Enter) em vez de arrastar.

---

## Passo 2: `XDisjuntor`

Clique com o botão direito em **SE_Lab.lib → Inserir → XControl** e renomeie para `XDisjuntor`.
Tamanho do XControl: **Width 2117 × Height 847** (80 × 32 px).

### Aba Propriedades

| Nome | Tipo | Valor inicial | Texto de ajuda |
|---|---|---|---|
| `Fechado` | Booleano | False | Bit "fechado" do equipamento (ex.: Driver1.D1.Value) |
| `Fonte` | Inteiro | 0 | 0 = sem tensão, 1 = LT1, 2 = LT2, 3 = paralelo |
| `Nome` | String | D? | Rótulo mostrado ao lado do símbolo |
| `Invalido` | Booleano | False | Posição inválida (00/11); só existe com os dois bits de estado |
| `SemDado` | Booleano | False | Qualidade ruim ou sem comunicação |

Deixe todas como **Pública** e **Persistente**.

### Aba Design: objetos

| Nome | Objeto | X | Y | Width | Height | Configuração fixa |
|---|---|---|---|---|---|---|
| `FigFechado` | Figura | 0 | 0 | 847 | 847 | Filename `disjuntor_fechado.emf`, OverrideFillMode = 2 |
| `FigAberto` | Figura | 0 | 0 | 847 | 847 | Filename `disjuntor_aberto.emf`, OverrideFillMode = 2 |
| `TxtNome` | Texto | 1005 | 0 | 688 | 847 | Segoe UI 10 pt negrito, cor RGB(230,234,238), fundo transparente, alinhado à esquerda e centralizado na vertical |
| `FigInvalido` | Figura | 1693 | 212 | 423 | 423 | Filename `marca_invalido.emf`, OverrideFillMode = 2, OverrideFillColor RGB(226,85,226) |
| `FigSemDado` | Figura | 1693 | 212 | 423 | 423 | Filename `qualidade_ruim.emf`, OverrideFillMode = 2, OverrideFillColor RGB(226,85,226) |

### Associações (aba Associações de cada objeto; Fonte escolhida no AppBrowser → XDisjuntor)

| Objeto.Propriedade | Tipo | Fonte | Configuração |
|---|---|---|---|
| `FigFechado.Visible` | Simples | `XDisjuntor.Fechado` | |
| `FigAberto.Visible` | Digital | `XDisjuntor.Fechado` | Valor ligado = **False**, valor desligado = **True** |
| `FigFechado.OverrideFillColor` | Tabela | `XDisjuntor.Fonte` | tabela de cores abaixo |
| `FigAberto.OverrideFillColor` | Tabela | `XDisjuntor.Fonte` | tabela de cores abaixo |
| `TxtNome.Value` | Simples | `XDisjuntor.Nome` | |
| `FigInvalido.Visible` | Simples | `XDisjuntor.Invalido` | |
| `FigSemDado.Visible` | Simples | `XDisjuntor.SemDado` | |

**Tabela de cores** (as mesmas linhas nas duas Figuras):

| Mín | Máx | Cor | RGB | Valor inteiro (BGR) |
|---|---|---|---|---|
| 0 | 0 | cinza, sem tensão | RGB(89,98,108) | 7103065 |
| 1 | 1 | azul, LT1 | RGB(76,154,255) | 16751180 |
| 2 | 2 | verde, LT2 | RGB(61,204,122) | 8047677 |
| 3 | 3 | branco, paralelo | RGB(233,237,240) | 15789545 |

---

## Passo 3: `XSeccionadora`

É igual ao `XDisjuntor`, mudando só os tamanhos e os arquivos.
Tamanho do XControl: **Width 2540 × Height 1270** (96 × 48 px).

| Nome | Objeto | X | Y | Width | Height | Filename |
|---|---|---|---|---|---|---|
| `FigFechada` | Figura | 0 | 0 | 1270 | 1270 | `seccionadora_fechada.emf` |
| `FigAberta` | Figura | 0 | 0 | 1270 | 1270 | `seccionadora_aberta.emf` |
| `TxtNome` | Texto | 1429 | 0 | 688 | 1270 | (texto, como no disjuntor) |
| `FigInvalido` | Figura | 2117 | 423 | 423 | 423 | `marca_invalido.emf` |
| `FigSemDado` | Figura | 2117 | 423 | 423 | 423 | `qualidade_ruim.emf` |

* **Propriedades:** as mesmas 5 (`Fechado`, `Fonte`, `Nome`, `Invalido`, `SemDado`).
* **Associações:** as mesmas, trocando a fonte por `XSeccionadora.*` e `FigFechado/FigAberto` por
  `FigFechada/FigAberta`.

---

## Passo 4: registrar e usar

1. Salve, clique com o botão direito em **Bibliotecas de Objetos** e escolha **Registrar Bibliotecas
   Carregadas**.
2. Na tela do sinótico, mantenha o fundo como está (esticado na tela de 1920 × 1009). As 8 linhas de
   `emf/linhas/` usam o mesmo retângulo: X 0, Y 0, Width 50800, Height 26696 (ver
   `MONTAGEM_XTOPOLOGIA.md`, Passo 3).
3. Insira as instâncias. Há duas formas:
   * **Manual:** insira cada XControl com o X/Y da `tabela_posicoes_e3.md`, porque a origem do XControl
     é o canto do símbolo. Depois ligue `Fechado` ao tag `Driver1.<nome>.Value` e preencha `Nome`.
   * **Por importação (não testada):** clique com o botão direito na tela, escolha **Importar** e
     selecione `instancias_tela.csv`.
     * O arquivo cria as 15 instâncias já posicionadas, com `Nome` e as associações de `Fechado` e
       `Fonte`.
     * Usa `;` como separador (padrão do Windows em português).
     * Linhas que o E3 não reconhecer são ignoradas sem erro, então confira se as 15 apareceram.
4. **Teste no Studio:** mude `Fechado` e `Fonte` de uma instância na Lista de Propriedades e veja o
   símbolo trocar de forma e de cor.

### Mapa das instâncias

| Instância | Classe | Fechado ← | Comando (coil, para o Nível 2) |
|---|---|---|---|
| S1, S2, S5 | XSeccionadora | Driver1.S1/S2/S5.Value | ControleS1/S2/S5 |
| S3, S4, S6, S7, S8, S9 | XSeccionadora | Driver1.<nome>.Value | não |
| D1, D3 | XDisjuntor | Driver1.D1/D3.Value | ControleD1/D3 |
| D2, D4, D5, D6 | XDisjuntor | Driver1.<nome>.Value | não |

---

## O que fica para depois

* **`Fonte`:** feito. Vem do XObject `Topologia` (`MONTAGEM_XTOPOLOGIA.md`).
* **`SemDado`:** pode ser ligada depois à qualidade do tag ou ao estado de comunicação do driver.
* **`Invalido`:** só faz sentido se as tags de "aberto" forem incluídas.
* **Comando por clique (Nível 2):** não entrou nesta versão.
