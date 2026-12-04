# Tabela de posicionamento no E3 (tela 1920 x 1009)

Gerada por `gerador/gerar_ihm.py`. X/Y = canto superior esquerdo do objeto.
Himetric = px x 26,4583. No E3, digite X, Y, Width e Height em Himetric.

A tela do projeto tem 1920 x 1009 px (50800 x 26696 Himetric).
O fundo foi desenhado em 1920 x 1080 e fica esticado na tela. As 8 linhas já são geradas em
1920 x 1009 (sem esticar), e os objetos de tamanho fixo (XControls, logotipos) têm o Y corrigido.

## Fundo e camadas: todos com o MESMO retângulo

**X 0, Y 0, Width 50800, Height 26696** (a tela inteira).

Camadas: acima do fundo e abaixo dos XControls. Em cada uma: OverrideFillMode = 2 e OverrideFillColor por Tabela (0 = 7103065, 1 = 16751180, 2 = 8047677, 3 = 15789545) a partir da coluna Cor.

| Arquivo | Cor ← | Contém |
|---|---|---|
| emf/linhas/linha_LT1.emf | fixo 1 (azul) | Seta LT1 e condutores S1-D1-S2 |
| emf/linhas/linha_LT2.emf | fixo 2 (verde) | Seta LT2 e condutores S3-D2-S4 |
| emf/linhas/linha_B1.emf | Dados.Topologia1.CorB1 | Barra B1 e descidas para S2, S4 e S5 |
| emf/linhas/linha_TR.emf | Dados.Topologia1.CorTR | S5-TR1, transformador, TR1-D3 |
| emf/linhas/linha_BP.emf | Dados.Topologia1.CorBP | Barra BP e ligacoes com D3, D6, S6 e S9 |
| emf/linhas/linha_BT.emf | Dados.Topologia1.CorBT | Barra BT e ligacoes com D6, S7 e S8 |
| emf/linhas/linha_AL1.emf | Dados.Topologia1.CorAL1 | S6-D4, D4-Carga 1, desvio S7 e seta |
| emf/linhas/linha_AL2.emf | Dados.Topologia1.CorAL2 | S9-D5, D5-Carga 2, desvio S8 e seta |

"fixo": sem associação, só OverrideFillColor = 16751180 (LT1) ou 8047677 (LT2).

## Equipamentos (XControls `Disjuntor` / `Seccionadora`, os que já estão montados)

| Equip. | XControl | X | Y | Width | Height | Fonte ← | Fechado ← | Coil |
|---|---|---|---|---|---|---|---|---|
| S1 | Seccionadora | 16298 | 3716 | 2540 | 1270 | fixo 1 | di0 | cl0 |
| D1 | Disjuntor | 16510 | 5509 | 2117 | 847 | fixo 1 | di4 | cl2 |
| S2 | Seccionadora | 16298 | 6880 | 2540 | 1270 | fixo 1 | di2 | cl1 |
| S3 | Seccionadora | 33232 | 3716 | 2540 | 1270 | fixo 2 | di6 | - |
| D2 | Disjuntor | 33443 | 5509 | 2117 | 847 | fixo 2 | di10 | - |
| S4 | Seccionadora | 33232 | 6880 | 2540 | 1270 | fixo 2 | di8 | - |
| S5 | Seccionadora | 16298 | 9648 | 2540 | 1270 | Dados.Topologia1.CorB1 | di12 | cl6 |
| D3 | Disjuntor | 16510 | 13617 | 2117 | 847 | Dados.Topologia1.CorTR | di14 | cl7 |
| D6 | Disjuntor | 33443 | 13815 | 2117 | 847 | Dados.Topologia1.CorBP | di28 | - |
| S6 | Seccionadora | 16298 | 17756 | 2540 | 1270 | Dados.Topologia1.CorBP | di16 | - |
| D4 | Disjuntor | 16510 | 19550 | 2117 | 847 | Dados.Topologia1.CorAL1 | di20 | - |
| S7 | Seccionadora | 18838 | 17756 | 2540 | 1270 | Dados.Topologia1.CorBT | di18 | - |
| S9 | Seccionadora | 33232 | 17756 | 2540 | 1270 | Dados.Topologia1.CorBP | di24 | - |
| D5 | Disjuntor | 33443 | 19550 | 2117 | 847 | Dados.Topologia1.CorAL2 | di26 | - |
| S8 | Seccionadora | 30692 | 17756 | 2540 | 1270 | Dados.Topologia1.CorBT | di22 | - |

## Cabeçalho: logotipos (Figura PNG, inserida como Recurso)

| Arquivo | X px | Y px | W x H px | X | Y | Width | Height |
|---|---|---|---|---|---|---|---|
| logos/unifei_marca_mono.png | 24 | 9.9 | 40 x 40 | 635 | 262 | 1058 | 1058 |
| logos/unifei_palavra_mono.png | 74 | 23.9 | 64 x 12 | 1958 | 632 | 1693 | 318 |
| logos/sel_mono.png | 1854 | 16.9 | 42 x 26 | 49054 | 447 | 1111 | 688 |

Cabeçalho, painel, rodapé, filetes e marcas das seções já estão no `fundo_limpo.emf`.
Painel arredondado: X 24, Y 80, 1872 x 928 px, raio 12 px.
