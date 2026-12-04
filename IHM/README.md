# Tela de sinótico: Bancada SEL (SE Lab UNIFEI)

Direção: **alta performance escura**, com **coloração por fonte**. O que é alimentado pela Linha 1 fica
azul, o que é alimentado pela Linha 2 fica verde, o paralelo LT1+LT2 fica branco e o que está sem tensão
fica cinza. Barras, condutores, setas, nós, transformador, disjuntores e seccionadoras trocam de cor.

Tudo é gerado por `gerador/gerar_ihm.py`, a partir de uma única geometria. Para mudar cor, tamanho ou
posição, edite o script e rode `python gerador/gerar_ihm.py`.

```
IHM/
├─ emf/simbolos/   15 símbolos EMF de cor única (o E3 aplica a cor)
├─ emf/linhas/    8 regiões coloríveis do tamanho da tela (LT1, LT2, B1, TR, BP, BT, Carga 1, Carga 2)
├─ emf/fundos/     fundo_limpo.emf e fundo_unifilar.emf (1920x1080; o unifilar serve de gabarito)
├─ logos/          UNIFEI (engrenagem + palavra) e SEL, em versão mono clara para o cabeçalho escuro
├─ xcontrol/       XControls, XObject de topologia, tela indexada de comando e o .csv das instâncias
├─ prototipos/     index.html, telas em 4 cenários, folha de símbolos e verificação GDI dos EMF
├─ tabela_posicoes_e3.md   X/Y/Width/Height em px e Himetric, com o nó elétrico de cada elemento
└─ gerador/gerar_ihm.py
```

## 1. Topologia

O lado da Carga 2 segue o painel frontal (folha 0120), a lógica da folha 0045 e o guia ECAA02A:
**S9 + D5** ficam na barra principal e **S8** é o desvio pela barra de transferência. A folha 0030 tem
os rótulos S8 e S9 trocados; vale registrar como não conformidade. TC, TP, para-raios e motores ficaram
de fora porque não são supervisionados.

## 2. Cores

| Uso | Cor | RGB no E3 |
|---|---|---|
| Fundo / painel / cabeçalho e rodapé | #23272C / #2B3036 / #1C1F23 | RGB(35,39,44) / RGB(43,48,54) / RGB(28,31,35) |
| Filetes e bordas | #363C43 | RGB(54,60,67) |
| Energizado pela **LT1** | #4C9AFF azul | RGB(76,154,255) |
| Energizado pela **LT2** | #3DCC7A verde | RGB(61,204,122) |
| LT1 + LT2 em **paralelo** (TPPM) | #E9EDF0 branco | RGB(233,237,240) |
| **Desenergizado** | #59626C cinza | RGB(89,98,108) |
| Estado inválido (00/11) | #E255E2 magenta | RGB(226,85,226) |
| Alarme 1 / 2 / 3 | #FF5040 / #FFC21A / #B79CFF | quadrado / triângulo / losango |
| Texto / secundário / terciário | #E6EAEE / #8E99A4 / #5F6A75 | RGB(230,234,238) / RGB(142,153,164) / RGB(95,106,117) |

* Fechado e aberto são mostrados **pela forma**: disjuntor cheio ou vazado, lâmina alinhada ou a 30°.
  A cor diz só **de onde vem a energia**. Assim o estado continua legível para daltônicos e em tons de
  cinza.
* Cor das linhas (modelo simples, `xcontrol/MONTAGEM_XTOPOLOGIA.md`): a cor é a da linha que chega na
  B1, e cada região acende quando o caminho até ela está fechado. Cada equipamento usa a cor da região
  de onde a energia vem; as entradas são fixas (D2 em espera fica verde e vazado).
* Tensões: 138 kV tem condutor de 4 px e barra de 8 px; 13,8 kV tem condutor de 2 px e barra de 6 px.

## 3. Composição da tela

```
┌ cabeçalho 64 px ─────────────────────────────────────────────────────────────────────────┐
│ [UNIFEI] │ Subestação Laboratório            Comunicação OK │ 14:41:10      │ [SEL]       │
│          │ Bancada de manobras SEL · Sinótico RTAC · IP      │ qui, 03 dez   │             │
├ painel arredondado (24,80) 1872 x 928, raio 12 ──────────────────────────────────────────┤
│ — SEÇÃO          unifilar centrado (colunas 640 / 1280)              — RESUMO            │
│   138 kV                                                              Fonte       LT1    │
│                                                                       Carga 1  pelo D4   │
├ rodapé 56 px: legenda (fontes · forma · marcas)                 Protótipo · cenário ─────┤
```

* **Cabeçalho:** os logotipos são Figuras PNG (posições no fim da `tabela_posicoes_e3.md`). Insira
  como Recurso, como os EMF. Título, comunicação e relógio são Textos do E3: o relógio e a comunicação
  ainda precisam de uma associação (hora do sistema e estado do Driver1); isso não foi verificado no E3.
* **Coluna de seções (esquerda):** rótulo e nível de tensão alinhados à altura de cada bloco. Só
  orientação, sem valores.
* **Resumo (direita):** quatro linhas de leitura rápida, para quem entra na sala entender a tela em 2 s.
  Sai da mesma lógica de topologia (seção 5). A fonte aparece na cor da linha, os demais valores em branco e "Sem tensão" em âmbar.
* **Rodapé:** só legenda. Nada pisca e nada é colorido sem motivo.
* Tipografia: Segoe UI. Título 16 semibold, rótulos de equipamento 13 bold, auxiliares 11.
* A marca curta (16 x 2 px) acima de cada título e os filetes de 1 px entre os blocos do cabeçalho
  fazem o papel de "acabamento" sem somar informação. Estão no `fundo_limpo.emf`.

## 4. Grade e proporção

* A tela do projeto no E3 tem 1920 x 1009 px (50800 x 26696 Himetric). Fundo e camadas são desenhados em
  1920 x 1080 e esticados; a tabela já corrige o Y dos objetos de tamanho fixo. Desenho base: 1920 x 1080 px. 1 px = **26,4583 Himetric**, então a tela tem 50800 x 28575 Himetric. O `.prj`
  ainda não define resolução; se mudar, ajuste `TELA_W/TELA_H` no script.
* A grade tem módulo de **8 px**: colunas, barras e pinos caem em múltiplos de 8.
* Tamanhos:
  * disjuntor: 32 x 32 px
  * seccionadora: 48 x 48 px
  * transformador: 64 x 48 px, em duas camadas (primário e secundário) no mesmo X/Y
  * seta LT/AL: 32 x 24 px
  * nó: 16 x 16 px
* Pinos: no centro das bordas de cima e de baixo de cada símbolo.
* Cada EMF tem o quadro gravado no tamanho exato. No E3, **digite** X, Y, Width e Height a partir de
  `tabela_posicoes_e3.md`, sem arrastar. O E3 estica o EMF para o retângulo do objeto, então a escala
  fica 1:1.
* O `fundo_unifilar.emf` traz barras e condutores com o vão exato de cada equipamento. Se o símbolo
  encaixa no vão, a posição está certa.
* Os valores supõem o Windows com escala de 100% no PC do laboratório.

## 5. Como cada elemento troca de cor no E3

**Figuras EMF** (equipamentos, transformador, setas e nós):
* Use `OverrideFillMode = 2` e associe `OverrideFillColor` à fonte do nó (0, 1, 2 ou 3) por uma
  associação por Tabela com as quatro cores da seção 2.
* O símbolo é só polígono preenchido de cor única, sem caneta e sem texto. Por isso o override pinta tudo
  por igual.
* A **forma** do equipamento troca por `Visible`: duas Figuras sobrepostas (fechado e aberto). Inválido
  e sem dado aparecem como marcas ao lado do rótulo. A montagem completa está em
  `xcontrol/MONTAGEM_XCONTROLS.md`.

**Barras e condutores:**
* Use linhas e retângulos nativos do E3, com as coordenadas da tabela.
* Associe a cor (`ForegroundColor` / `FillColor`) ao mesmo valor de fonte.
* O `fundo_unifilar.emf` fica por baixo, como gabarito e como cor "desenergizado".

**Cálculo da fonte:** é o XObject `Topologia`.
* O script é gerado de `gerador/topologia_vbs.py` e fica em `xcontrol/Topologia_Recalcular.vbs`.
* Ele foi testado no `cscript` contra a mesma lógica dos protótipos, em todas as combinações.
* A montagem passo a passo está em `xcontrol/MONTAGEM_XTOPOLOGIA.md`.

## 6. Limites com as 20 tags atuais

* O projeto lê só o bit "fechado" de cada equipamento. Por isso o estado inválido 00/11 não é
  observável; o símbolo indefinido serve para qualidade ruim ou para o trânsito depois de um comando.
* O projeto usa só as 20 tags do Driver1 (15 estados + 5 saídas). A falta de tensão nas linhas (chaves
  27-1/27-2, di30/di31) não é lida: a coloração considera LT1 e LT2 sempre com tensão.

## 7. A conferir no E3

1. Inserir `disjuntor_aberto.emf` com `OverrideFillMode = 2` e confirmar que o interior continua
   transparente.
2. Ver se o E3 desenha o EMF com antisserrilhado (a verificação GDI em `prototipos/` é sem
   antisserrilhado).
3. Ver se o PNG dos logotipos fica nítido no tamanho final (40 px de altura). Se borrar, gere de novo
   no tamanho exato em vez de deixar o E3 reduzir.
