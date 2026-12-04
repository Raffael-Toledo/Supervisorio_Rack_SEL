# Cor das linhas: XObject `Topologia` (instância `Dados.Topologia1`)

## Onde estamos

- [x] XControls `Disjuntor` / `Seccionadora` montados.
- [x] Passo 0, o teste do evento na instância.
- [x] As 8 linhas de `emf/linhas/` na tela, com a cor por Tabela.
- [ ] **Passo 1:** propriedades novas no XObject `Topologia`.
- [ ] **Passo 2:** colar o script novo no evento `Recalcular` (200 ms).
- [ ] **Passo 3.1:** entradas ← `Driver1`.
- [ ] **Passo 3.3:** propriedade `Fonte` de cada XControl na tela.
- [ ] **Passo 3.4:** textos do Resumo.
- [ ] **Passo 4:** conferência.

## A ideia

A energia só segue um caminho: **LT → B1 → TR1 → BP → (BT) → cargas**. Por isso duas perguntas
resolvem a cor:

1. **Qual linha chega na B1?**
   * LT1 chega se S1, D1 e S2 estiverem fechados.
   * LT2 chega se S3, D2 e S4 estiverem fechados.
   * As duas juntas = paralelo.

   O resultado é a **cor**: 0 cinza, 1 azul, 2 verde, 3 branco.
2. **Até onde a energia vai?** Cada região "acende" com essa cor quando o caminho até ela está fechado.

| Região | Acende quando |
|---|---|
| B1 | alguma linha chega |
| TR | B1 + S5 |
| BP | TR + D3 |
| Carga 1 | BP + S6 + D4, **ou** BT + S7 |
| Carga 2 | BP + S9 + D5, **ou** BT + S8 |
| BT | BP + D6, **ou** pelo desvio de uma carga alimentada (S7 / S8) |

O desenho das linhas são **8 arquivos fixos** em `emf/linhas/`, um por região. Só muda a cor de
cada um.

**Simplificação aceita:** dentro de uma região tudo tem a mesma cor. Por exemplo, o trecho S6–D4 fica
com a cor da Carga 1 mesmo com o S6 aberto. Os XControls é que mostram aberto ou fechado.

O script (`Topologia_Recalcular.vbs`, cerca de 50 linhas) foi testado no `cscript` nas 32.768
combinações das 15 chaves, com 0 divergências em relação aos protótipos.
Para regenerar: `python gerador/topologia_vbs.py --testar`.

---

## Passo 1: propriedades do XObject

Todas **Públicas**, sem Persistente.

| Propriedades | Tipo | Valor inicial |
|---|---|---|
| `S1, D1, S2, S3, D2, S4, S5, D3, D6, S6, D4, S7, S9, D5, S8` (entradas) | Booleano | False |
| `CorB1, CorTR, CorBP, CorBT, CorAL1, CorAL2` (saídas) | Inteiro | 0 |
| `TxtFonte, TxtCarga1, TxtCarga2, TxtBT` (textos do resumo) | String | vazio |

Se você já criou as propriedades antigas (`Fonte…`, `Res…`), pode apagá-las.

## Passo 2: o evento

Na **instância** `Dados.Topologia1`, aba Scripts, configure um evento só:
* **Nome:** `Recalcular`.
* **Expressão:** `True`.
* **Condição:** *Sempre que a expressão for verdadeira*.
* **Repetir:** marcado, **200 ms**.

Cole nele todo o conteúdo de `Topologia_Recalcular.vbs`, apagando o que houver antes.
* O script só grava uma saída quando o valor muda.
* Um tag sem comunicação conta como aberto.

## Passo 3: ligações

1. **Entradas:** `Dados.Topologia1.S1 … S8` ← `Driver1.<nome>.Value`.
2. **Linhas:** 8 Figuras, todas com o **mesmo retângulo do fundo**: X 0, Y 0, Width 50800, Height
   26696.
   * Os arquivos já são gerados em **1920 × 1009**, a resolução da `TelaSinotico`. O E3 não estica
     nada: espessuras e símbolos ficam no tamanho real.
   * Simulação da tela com os XControls nas posições da tabela: `prototipos/verificacao_linhas_1009.png`.
   * **Ordem:** acima do fundo e abaixo dos XControls.
   * **Em cada Figura:** `OverrideFillMode = 2`. `OverrideFillColor` vem por **Tabela**:
     0 → 7103065, 1 → 16751180, 2 → 8047677, 3 → 15789545.
   * **Atalho:** monte uma, copie 7 vezes e troque só o `Filename` e a fonte.

   | Arquivo | Cor |
   |---|---|
   | `linha_LT1.emf` | fixa: `OverrideFillColor = 16751180`, sem associação |
   | `linha_LT2.emf` | fixa: `OverrideFillColor = 8047677`, sem associação |
   | `linha_B1.emf` | Tabela ← `Dados.Topologia1.CorB1` |
   | `linha_TR.emf` (inclui o transformador) | Tabela ← `Dados.Topologia1.CorTR` |
   | `linha_BP.emf` | Tabela ← `Dados.Topologia1.CorBP` |
   | `linha_BT.emf` | Tabela ← `Dados.Topologia1.CorBT` |
   | `linha_AL1.emf` | Tabela ← `Dados.Topologia1.CorAL1` |
   | `linha_AL2.emf` | Tabela ← `Dados.Topologia1.CorAL2` |

   * Se você tinha inserido `trafo_primario/secundario.emf` ou os arquivos antigos de
     `emf/trechos/`, apague essas Figuras. Os trechos foram removidos.
3. **XControls (os seus, sem mudança):** além de `Fechado ← Driver1.<nome>.Value`, ligue `Fonte`:

   | XControl | Fonte |
   |---|---|
   | S1, D1, S2 | valor fixo **1** |
   | S3, D2, S4 | valor fixo **2** |
   | S5 | `Dados.Topologia1.CorB1` |
   | D3 | `Dados.Topologia1.CorTR` |
   | D6, S6, S9 | `Dados.Topologia1.CorBP` |
   | D4 | `Dados.Topologia1.CorAL1` |
   | D5 | `Dados.Topologia1.CorAL2` |
   | S7, S8 | `Dados.Topologia1.CorBT` |

   * Cada equipamento recebe a cor do lado de onde a energia vem.
   * As posições estão na `tabela_posicoes_e3.md`, com o tamanho original dos XControls.
4. **Resumo (coluna da direita):**

   | Texto | `Value` ← | Cor (`TextColor`, por Tabela) ← |
   |---|---|---|
   | Fonte | `TxtFonte` | `CorB1`: 0 → âmbar 1753855 · 1 → 16751180 · 2 → 8047677 · 3 → 15789545 |
   | Carga 1 | `TxtCarga1` | `CorAL1`: 0 → âmbar 1753855 · 1 a 3 → texto 15657702 |
   | Carga 2 | `TxtCarga2` | `CorAL2`: igual à Carga 1 |
   | Barra de transferência | `TxtBT` | `CorBT`: 0 → 10787214 · 1 a 3 → 15657702 |

## Passo 4: conferência

Compare a tela com `prototipos/sinotico_*.png`. Sem a bancada, altere as entradas de
`Dados.Topologia1` pelo E3 Watch.

| Teste | O que fazer | O que deve aparecer |
|---|---|---|
| 1 | Situação normal | Tudo azul. |
| 2 | Abra D1 e feche D2 | Tudo verde da B1 para baixo. |
| 3 | D1 e D2 fechados | Tudo branco. |
| 4 | Abra S5 | Tudo cinza do TR1 para baixo. |
