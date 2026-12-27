# HBCI 0.8.0 · Ciclo 8 · Fluxo de valores

A CLI instalada e o cliente Harbour mostram origens e consumidores
a partir de uma rotina de entrada. Em Main, a escrita de B alcança o
argumento de MyFunc, seu formal P, o argumento de MyFunc1, o formal da
folha, sua expressão de retorno, a escrita de X, o retorno intermediário,
a escrita de A e a adição consumidora. O percurso distingue relações
derivadas do P-code de ligações entre unidades condicionadas ao provedor.

Base `8070bb342c7297df4cbe6066db7aef5ca5672f0d`. Configuração declarada
por Diego GPT-6.2 Sol, esforço Light e velocidade Standard. Sem subagentes.

## Aceite

| Etapa | Estado | Evidência e limite |
|---|---|---|
| 56 | Parcial | Receive distingue omissão, NIL explícito, referência local, referência de função, bloco e extra. Pair distingue o formal sem argumento. A VM confirma PCount, NIL e repasse variádico na fixture. A expansão de cardinalidade dinâmica e omissões em DO têm cobertura parcial |
| 57 | Completo no recorte | Só a escrita de 20 alcança o retorno de Overwrite. Branches conserva escritas alternativas, atualização que lê X, laço e dois retornos. O produto de Dead contém o literal 5. A viabilidade dos ramos permanece aberta |
| 58 | Completo no recorte | As chamadas com 10 e 20 têm instâncias próprias. Quatro ocorrências aninhadas, repetidas e produzidas por CH têm IDs distintos. A recursão direta e a mútua param no limite de contexto e o resultado sinaliza a fronteira |
| 59 | Parcial | Todos os elos aparecem com provedores possíveis. Os replays de link confirmam MyFunc quando ancorados em Main e MyFunc1 quando ancorados em Middle. Cada consulta conserva a fronteira candidata da outra unidade. O programa exato emite 22. A fixture de checkpoints observa 1, 2, 2 e 22 |
| 60 | Completo no recorte | CLI e Harbour percorrem nos dois sentidos com paginação, IDs, histórico e recusa de obsolescência. Editar a folha coleta uma unidade e reaproveita três. A coleta limpa concorda em nós e arestas normalizados |

## Evidência e limites

A árvore oficial na emissão fornece a lista ordenada. Uma omissão em
lista de expressão usa HB_ET_NONE e NIL explícito usa HB_ET_NIL.
Ambos podem gerar PUSHNIL. As produções de DO podem criar NIL
diretamente. Na VM, o frame conhece a contagem efetivamente passada
e preenche os formais restantes com NIL. O ensaio variádico verifica
o repasse efetivo. A análise estática de PUSHVPARAMS e de grupos de
tamanho desconhecido permanece aberta.

O observador privado exporta limites das instruções finais por
hb_compPCodeSize, slots dos frames e operandos de um subconjunto de
opcodes. Saltos determinam o CFG, e os casos correspondentes da VM
fundamentam os efeitos de pilha e locais. O otimizador pode trocar
FUNCTION seguido de RETVALUE por DO. Esse caso flui pelo registrador
de retorno observado na semântica da VM.

A posição física e a cadeia PP de chamadas vêm do observador
existente. O código final mantém offsets, unidade e anotação de linha
quando emitida. A posição física de cada subexpressão e a
correspondência entre expressão original, redução e instrução final
têm cobertura parcial. Dead confirma o literal 5 no produto e a
ausência de 99 no fluxo. Falta a correlação do intervalo da árvore
eliminada com a decisão de otimização.

O ponto fixo une as definições possíveis nas junções do CFG. Uma
escrita substitui o conjunto no respectivo caminho. O consumo de dados
pelo predicado aparece no grafo e os destinos dos saltos constam
em campo próprio. Dependência de controle por dominância e
viabilidade de predicados ficam em aberto. O contador de instruções
não visitadas pode incluir posições após fronteiras sem cobertura.

A análise instancia o resumo por pilha de ocorrências. O padrão
abre quatro chamadas, o máximo configurável é oito, e há um orçamento
global de 256 contextos. As fronteiras interrompem a expansão, sem
fundir formais de chamadas distintas. A passagem de referência de
função e criação de bloco são registradas. Binding associa o bloco
ao formal e ao receptor dinâmico. A seleção na invocação continua
aberta. Efeitos via referência ou captura e o estado de destinos
dinâmicos ainda precisam de evidência. O recorte evita conclusões
globais quando uma instrução tem efeito desconhecido.

Os estados compiler_local e build_selected identificam a origem de
uma ligação. possible_provider representa uma hipótese de provedor
dentro da visão. possible marca definições que podem alcançar o uso.
As sessões isoladas só testemunham produtos de fixtures. O ciclo
opera com a linguagem oficial e preserva a direção de analisabilidade
gradual, declarações explícitas e fronteiras confiáveis.

## Variantes de Main e matriz por perfil

| Controle | Evidência e primeiro elo em aberto |
|---|---|
| Três PRGs, gc0 | Cadeia possível até A + 20. Sem build, falta seleção de MyFunc. Um replay ancorado em Main confirma MyFunc e outro, ancorado em Middle, confirma MyFunc1. Faltam as duas seleções no mesmo contexto |
| X sem LOCAL | A escrita e a leitura dinâmicas têm fronteiras distintas. Falta provar que ambas referenciam a mesma célula. Retorno e consumidor permanecem visíveis |
| Folha com retornos alternativos | Dois retornos possíveis. A coleta incremental reaproveita 3/4 gerações |
| Segundo chamador | OtherCaller abre uma instância própria de MyFunc |
| Provedor ausente, 2/2 unidades | A ocorrência de MyFunc1 perde o destino. X, o retorno de MyFunc e o consumidor de A permanecem registrados |
| gc3, 4/4 unidades | Mantém a escrita de X e separa a receita |
| CH, perfil direto | Repeated preserva o PP e o offset final. No controle de três PRGs, a regra THROUGH_CH produz MyFunc e mantém o percurso de B até A |
| Make Core, 112/112 unidades | Alert e seus relacionamentos validados pelo grafo cumulativo |
| Direto real, 4/4 unidades | Alert no RTL, JDOY na biblioteca, HBRawVersion em hbi18n e Main em extras. Respectivamente 8, 53, 36 e 365 nós, com 1, 2, 6 e 47 fronteiras |
| ABI 4–8 | Snapshots preservam a cobertura original. O upgrade de ABI 8 reproduziu as duas relações de chamada, registrou ausência de instruções de valor no histórico e coletou três unidades com ABI 9 |

## Medições

Em 12 processos novos, a consulta do app teve mediana de 75,893 ms.
O comando version, usado como aproximação do custo de partida, teve
mediana de 67,355 ms. Construir o fluxo levou 0,512 ms, percorrer
0,095 ms e repetir a serialização da resposta em Python, 0,122 ms.
Pico de RSS de 27.844 KiB e 20.611–20.613 bytes por resposta.
Indexar as quatro unidades levou 170,817 ms. Os updates sem edição e
com alteração da folha levaram 93,995 e 110,513 ms. O estado acumulado
ocupou 5.693.538 bytes.

A consulta sem link lê três gerações dentre quatro e reutiliza o
resumo local entre instâncias. A consulta com build recompõe a
projeção de seleção existente. O custo dessa fase aparece em
build_relationship_ms e integra o tempo de construção quando presente.
Os dois replays de seleção custaram 2,661 e 2,702 ms nessa fase.
O processo reconstrói seu recorte a cada invocação. Cache derivado entre processos ficou como dívida.

Na carga Make Core com 112 unidades, base e candidato usaram
62.952.580 e 69.878.916 bytes. A primeira coleta levou 13.257,418 e
16.893,810 ms. O update quente levou 168,773 e 174,543 ms. Na consulta
de chamados de Alert, a mediana de construção do grafo passou de
589,408 para 756,438 ms em oito amostras. Para impacto passou de
621,864 para 886,007 ms. Houve concorrência com outras baterias em
parte da execução. [Amostras dos valores](results/values.json) ·
[Core base](results/core-baseline.json) · [Core candidato](results/core-candidate.json)

## Regressão cumulativa

| Recorte | Resultado |
|---|---|
| Receitas e produtos históricos | 18/18 com comparação de produtos e projeções do compilador |
| RTL, Core e m19 | RTL 74/74 elegíveis entre 112 descobertas, Core 112/112 e m19 62/62 |
| Contrib | 74 descritores, 15 aceitos, 58 recusados e 1 excluído. O universo histórico de 301 usa outro recorte |
| PP e semântica | Cinco etapas PP, quatro controles de revisão e seis grupos semânticos |
| Link, VM, HRB e proveniência | gc0 a gc3, três envios, três programas virtuais, repetição de sessão e cinco mutações controladas |
| Instalação e compatibilidade | ABI inválido e receita Make divergente recusados. Reversão, armazenamento, distribuição e adoção exercitados |
| Recuperação | Corrupção controlada recuperada com integridade verificada |
| Cliente Harbour | Ensaios cumulativos de chamadas e paginação direta e reversa do ciclo atual |

[Resultados compactos, amostras por receita e recusas por perfil](results/regression.json)

## Protocolo e reprodução

O contrato experimental é hbci.value-flow versão 1. O ID de valor
combina rotina, contexto de ocorrência e posição no resumo. O ID de
aresta deriva dos extremos e do papel. Mantenha a entrada, o snapshot,
a direção e os limites entre páginas. next_offset pagina o resultado
observado. truncated sinaliza limites de travessia. gaps conserva as
fronteiras da construção. A ABI 9 é aditiva e o leitor aceita ABIs 4–9.

```bash
lab=experiments/upstream-intelligence/56-60-values
"$lab/reproduce.sh" values
"$lab/reproduce.sh" runtime
"$lab/reproduce.sh" upgrade
"$lab/reproduce.sh" historical
experiments/upstream-intelligence/51-55-calls/reproduce.sh calls
experiments/upstream-intelligence/51-55-calls/reproduce.sh core
```

[Prompt Codex](../hbci/AGENTS-HBCI.md) · [CLI](../hbci/ADOPTION.md) ·
[Cliente Harbour](HARBOUR.md) · [Sessões isoladas](results/runtime.json) ·
[Decisões](DECISIONS.md) · [Falhas e correções](PROGRESS.md) · [Dívida](DEBT.md)
