# Estudo dos intertravamentos da bancada

**Fonte:** projeto elétrico `SubEstacaoLab_EL_Final.pdf` (UNIFEI-B-EL-001):
* folhas de comando 0040 a 0046;
* máscara das comutadoras, folha 0113.

Li o circuito de cada bobina, contato por contato.

---

## 1. Como cada equipamento é ligado

Todas as folhas seguem o mesmo padrão. Cada equipamento tem um relé 55.34 que, energizado, mantém o
equipamento **fechado**. Esse relé recebe energia por dois caminhos independentes:

| Caminho | Origem | Passa pelo intertravamento? |
|---|---|---|
| **Nível 0** | Barramento "NÍVEL 0": botões DX (abrir, NF) e LX (fechar, NA), selo do próprio relé e contatos dos outros equipamentos | **Sim** |
| **Nível 1/2** | Barramento "NÍVEL 1/2": saída do RTAC (UCD1, `OUT.Dxx`) ou do SEL-751 (UPD1), ligada **direto** no relé | **Não** |

No Nível 2, a saída do RTAC chega na bobina **por fora de todos os contatos de intertravamento**.
Fica no caminho só o que está em série com a própria bobina, que são as chaves de simulação (item 4).
Se o E3 mandar fechar a S2 com o D1 fechado, a S2 fecha.

---

## 2. Regras do Nível 0, equipamento por equipamento

Nas seccionadoras o padrão é sempre o mesmo, e vale para **fechar e para abrir**:
* **Fechar:** o botão LX passa por um contato NF do disjuntor, ou seja, só funciona com o disjuntor
  aberto.
* **Abrir:** um contato NA do disjuntor fica em paralelo com o botão DX. Com o disjuntor fechado, apertar
  DX não abre nada.

O motivo é que uma seccionadora não pode abrir nem fechar com carga: quem interrompe corrente é o
disjuntor.

| Equip. | Fechar só se | Abrir só se | Folha |
|---|---|---|---|
| **S1** | D1 aberto | D1 aberto | 0040 |
| **S2** | D1 aberto | D1 aberto | 0040 |
| **S3** | D2 aberto | D2 aberto | 0041 |
| **S4** | D2 aberto | D2 aberto | 0041 |
| **S5** | D1 **e** D2 abertos | D1 **e** D2 abertos (e CH-1 fora da Simulação 2) | 0043 |
| **S6** | D4 aberto | D4 aberto | 0044 |
| **S9** | D5 aberto | D5 aberto | 0045 |
| **S7** (desvio do D4) | D6 **fechado** e S8 aberta | D6 aberto | 0044 |
| **S8** (desvio do D5) | D6 **fechado** e S7 aberta | D6 aberto | 0045 |
| **D1** | Tensão na LT1 (27-1) e D2 aberto, ou 43-LT em TPPM; CH-1 fora da Simulação 1 | livre (DX), além da abertura automática | 0040 / 0042 |
| **D2** | Tensão na LT2 (27-2) e D1 aberto, ou 43-LT em TPPM | livre (DX), além da abertura automática | 0041 / 0042 |
| **D3** | livre | livre (CH-1/CH-2: ver item 4) | 0043 |
| **D4, D5** | livre | livre | 0044 / 0045 |
| **D6** | livre (CH-2 fora da Simulação 2) | livre | 0046 |

**S7 e S8 são diferentes das outras.** Elas **fecham** com o D6 fechado, isto é, com a BT energizada.
Assim elas fecham em paralelo com o caminho do D4/D5, sem diferença de tensão entre os lados. Elas só
**abrem** com o D6 aberto, quando não há mais corrente passando. A S8 aberta (para a S7) e a S7 aberta
(para a S8) impedem que as duas cargas fiquem ligadas pela BT ao mesmo tempo.

**D1 e D2 (folha 0042)** têm a lógica de transferência, comandada pela seletora 43-LT:

| 43-LT | Comportamento |
|---|---|
| **TAL** | Se falta tensão numa linha (27-x), o disjuntor dela abre sozinho e o da outra linha fecha. |
| **TPPM** | Permite fechar um disjuntor com o outro fechado. Assim que os dois estão fechados, o outro abre sozinho (paralelismo momentâneo). |
| **BLOQ** | Nada automático. Um disjuntor só fecha com o outro aberto. |

---

## 3. O que deixa de funcionar no Nível 2

| Proteção | Nível 0 | Nível 2 |
|---|---|---|
| Seccionadora só manobra com o disjuntor aberto | relés | **nada** |
| S7/S8 só com o D6 fechado | relés | **nada** |
| D1 e D2 não ficam em paralelo (fora do TPPM) | relés | **nada** |
| Disjuntor de linha só fecha com tensão (27-x) | relés | **nada** |
| Transferência automática (TAL/TPPM) | relés | **nada** |
| Chaves de simulação CH-1/CH-2 | em série | **continuam agindo** |

---

## 4. CH-1 e CH-2: chaves de simulação de falha

Folha 0113, notas em vermelho. São comutadoras de 3 posições que **simulam um equipamento que não obedece
ao comando**:

| Chave | Posição | Efeito |
|---|---|---|
| CH-1 | 1 · Simulação 1 | Impede o **fechamento do D1** |
| CH-1 | 2 · Simulação 2 | Impede a **abertura da S5** |
| CH-2 | 1 · Simulação 1 | Impede a **abertura do D3** |
| CH-2 | 2 · Simulação 2 | Impede o **fechamento do D6** |

Elas agem **também no Nível 2**, porque estão em série com a bobina ou seguram o selo pelo "+". Com
elas, o E3 manda o comando e o equipamento não muda de posição.

Nenhuma delas aparece nas 20 tags, então o E3 não sabe a posição dessas chaves. Ele só consegue
perceber o efeito: a coil diz "fechar" e a posição continua "aberta".

---

## 5. O que o E3 precisa fazer no Nível 2

### 5.1 Regras para as 5 saídas escolhidas (caminho LT1 → BP)

| Equip. | Coil | Fechar só se | Abrir só se | Folha |
|---|---|---|---|---|
| S1 | ControleS1 · cl0 | D1 aberto | D1 aberto | 0040 |
| D1 | ControleD1 · cl2 | D2 aberto (sem paralelo LT1/LT2) | livre | 0040 / 0042 |
| S2 | ControleS2 · cl1 | D1 aberto | D1 aberto | 0040 |
| S5 | ControleS5 · cl6 | D1 **e** D2 abertos | D1 **e** D2 abertos | 0043 |
| D3 | ControleD3 · cl7 | livre | livre | 0043 |

O D1 só fecha com o D2 aberto. No Nível 0, o paralelismo é permitido em TPPM porque a lógica de relés
abre o outro disjuntor sozinha. O E3 não comanda o D2, então não pode deixar as duas linhas em paralelo.

**Se as tags de controle forem trocadas**, a regra do novo equipamento está na tabela do item 2. Atenção
com S7 e S8: as condições para fechar e para abrir são diferentes.

### 5.2 Proteções na tela de comando

1. **Botão desabilitado** quando a regra não é atendida, com o motivo escrito ("Bloqueado: abra D1").
2. **Conferir de novo no clique, antes de escrever a coil.** Entre abrir o popup e confirmar, alguém pode
   ter mexido na bancada. O script relê as tags na hora e só escreve se a regra ainda vale.
3. **Dado ruim = bloqueado.** Se qualquer tag usada na regra estiver com `Quality < 192`, o comando
   fica bloqueado. Sem saber o estado do disjuntor, não dá para garantir a regra.
4. **Confirmação** antes de enviar, como já está no protótipo.
5. **Supervisão do comando.** Depois de escrever, espere alguns segundos (por exemplo, 5 s). Se a posição
   não acompanhar a coil, mostre **"Comando não executado"**.
   * É exatamente o que acontece com a CH-1 em Simulação 2 ao tentar abrir a S5.
   * Esse aviso transforma o exercício de simulação de falha numa coisa visível no supervisório.
   * **Fica para depois da Fase B.** A primeira versão ("Último comando", sem prazo) foi tirada do popup
     por repetir a Posição. Se voltar, tem que ter o prazo e o estado "não executado".
6. **O E3 nunca escreve coil sozinho.** Só por comando confirmado do operador. A exceção é igualar a
   coil à posição atual antes da troca para o Nível 2.

### 5.3 O que o E3 não consegue proteger

* **Os 10 equipamentos sem coil** (S3, D2, S4, S6, D4, S7, S9, D5, S8, D6) não são comandados pelo E3. No Nível 2, eles
  ficam com o valor que a saída do RTAC tiver e **não têm intertravamento nenhum**.
* **Troca de nível.** Quando a bancada passa para o Nível 2, cada equipamento vai para o valor da sua saída
  no RTAC. Se a saída estiver em 0, o equipamento abre. Uma seccionadora pode abrir com carga se o
  disjuntor dela estiver fechado.
  * Isso vale para as 5 com coil, se ninguém igualar a coil antes.
  * Vale para as outras 10 de qualquer jeito.
* **Lógica do próprio RTAC.** Se houver lógica configurada no AcSELerator RTAC, ela não aparece nas
  folhas. Vale confirmar com o professor se o RTAC já faz algum intertravamento.

**Recomendação para a troca de nível:**
* faça a troca com os disjuntores abertos, ou seja, com a bancada sem carga;
* confira antes, no AcSELerator, o estado das 15 saídas.

---

## 6. O E3 consegue saber o nível de operação?

**Como o nível é trocado** (folha 0035 e Guia ECAA02A, item 2):
* A troca é feita pela **IHM do controlador** e executada por uma **saída do próprio RTAC**, a
  `OUT.A101` (UCD1, contato reversível):
  * repouso, A02–A01: alimenta o barramento **NÍVEL 0**;
  * acionada, A02–A03: alimenta o barramento **NÍVEL 1/2**.
* Ou seja, **o RTAC sabe o nível**: é ele quem aciona a OUT.A101 e quem tem a seleção da IHM.

**O que existe hoje para o E3:**
* **Mapa Modbus:** são 47 pontos, 32 Discrete Inputs (INC01–INC32) e 15 Coils (OUTD01–OUTD15).
  Nenhum é o nível. INC31/INC32 são as chaves de tensão das linhas (OK/27L).
* **Fiação:** nenhuma entrada digital monitora os barramentos NÍVEL 0 / NÍVEL 1/2.
* **Resultado:** com o mapa atual, **não há como ler o nível**.

**Como passar a ter, mudando o projeto do RTAC** (AcSELerator RTAC, com o professor):
1. **Um ponto a mais no servidor Modbus do RTAC**, por exemplo um Discrete Input 32 com o estado da
   `OUT.A101` ou da variável de nível da IHM.
   * O E3 lê como `di32`.
   * Custa **1 tag**. As 20 estão ocupadas, então outra tem que sair.
   * O manual do E3 confirma que elementos de bloco também contam como tag.
2. **Um registrador com vários bits**, por exemplo um Input Register com os estados empacotados mais o
   nível.
   * Uma tag do E3 traz 16 bits.
   * Resolve o limite de 20 tags de vez, mas mexe mais no projeto do RTAC.

**Teste rápido antes de pedir mudança:** o projeto do RTAC pode ter mais pontos mapeados do que o guia
lista.
* Desative temporariamente uma tag e crie uma de teste em `di32` (depois `di33`, `cl15`…).
* Se vier com `Quality` 192, o endereço existe. Veja se o valor muda ao trocar o nível na IHM.
* Se vier com qualidade ruim ou exceção Modbus, o endereço não está mapeado.
