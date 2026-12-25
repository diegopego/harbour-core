# Upstream 12 — parâmetros e capturas de codeblocks

Em `src/rtl/dbedit.prg:97`, o Harbour ligou `nRecs` ao parâmetro
declarado no próprio bloco e `lAppend` ao LOCAL de `dbEdit` declarado
na linha 67. **Somente `lAppend` foi capturado.** Na primeira seleção
desse LOCAL, o compilador criou um descritor em `pDetached` do bloco
de `skipBlock` e emitiu a posição 20 da declaração na tabela de
capturas. O descritor tem posição de uso −1 e identidade própria.
[Observações auditáveis](results/observations.json)

| Símbolo e papel em `src/rtl/dbedit.prg` | Linha:coluna | Bytes | PP | Quadro proprietário | Declaração ou alvo |
| --- | --- | --- | ---: | --- | --- |
| Abertura do bloco | 97:25 | [3941,3942) | 245 | dbEdit | bloco 1 |
| `nRecs`, parâmetro próprio | 97:28 | [3944,3949) | 247 | bloco 1 | P1 |
| `nRecs`, leitura no argumento | 97:45 | [3961,3966) | 251 | bloco 1 | P1, seleção 5, escopo 2, posição 1 |
| `lAppend`, LOCAL | 67:23 | [3025,3032) | 51 | dbEdit | 20 |
| `lAppend`, leitura no argumento | 97:52 | [3968,3975) | 253 | bloco 1 | 20, seleção 7, descritor 1, escopo 1, posição −1 |
| `lAppend`, escrita | 187:4 | [7196,7203) | 726 | dbEdit | 20, gerador 442 do fluxo herdado, escopo 2, posição 20 |
| `lAppend`, parâmetro | 288:53 | [10071,10078) | 1191 | CallUser | 31 |
| `lAppend`, leitura | 295:14 | [10216,10223) | 1222 | CallUser | 31 |
| `nRecs`, parâmetro | 367:26 | [12285,12290) | 1592 | Skipped | 36 |
| `lAppend`, parâmetro | 367:33 | [12292,12299) | 1594 | Skipped | 37 |
| `nRecs`, leitura | 373:12 | [12373,12378) | 1615 | Skipped | 36 |
| `lAppend`, leitura | 374:27 | [12410,12417) | 1625 | Skipped | 37 |

As posições físicas da tabela são simples e foram confirmadas nos bytes
da revisão. Os dois argumentos da chamada têm identidades próprias,
distintas das declarações formais de `Skipped`. A geração do bloco na
linha 97 e a atribuição na linha 187 foram observadas separadamente.
Ficam em aberto o instante da chamada e o valor lido pela execução de
`dbEdit`. O PRG real foi compilado até C.

## Elo nativo

A ação de `BlockVarList` fornece a sequência do identificador ao
observador. A observação identifica o `HB_CBVAR` inserido pela ação
nativa. Quando o gerador percorre essa lista, a inserção do `HB_HVAR`
em `pLocals` associa o objeto novo ao parâmetro de origem. O corpo do
bloco curto é gerado depois da ação que o constrói. O ID do bloco
acompanha a expressão até a criação de cada quadro de geração. O
primeiro ensaio encontrou a lacuna física em `CBSTART`: havia sequência
Bison, mas raiz 0 para a chave. O acréscimo mínimo observa a chave
produzida e entregue pelo PP oficial em um fluxo lateral. As
identidades de declaração e uso continuam no transporte do 07–11.

Na resolução, os geradores de leitura, escrita e referência passam a
expressão já identificada para a mesma busca nativa. No caminho de
captura, a observação guarda o `HB_HVAR` original antes que `pVar`
seja substituído. Na reutilização, a posição devolvida pela busca
nativa identifica o descritor vivo na lista observada. O vínculo usa
também o objeto original e o quadro que contém a lista. O gerador do
quadro confirma a entrada correspondente na tabela emitida. O
observador registra as buscas auxiliares mesmo quando falta expressão.
IDs de expressão, parâmetro, quadro, instância de parâmetro no quadro
e descritor têm vidas delimitadas e terminam antes do reuso. Os IDs
publicados pertencem à compilação e não identificam objetos da VM.

## Fixtures e casos negativos

| Caso e perfil | Expressões de uso no bloco | Eventos de busca no bloco | Descritores criados | Resultado |
| --- | ---: | ---: | ---: | --- |
| Escape | 4 | 4 | 2 | `own` próprio, duas leituras de `saved` com inserção e reutilização, captura de `outer` |
| Siblings, em cada perfil | 5 | 5 | 2 | Escrita e leitura de `shared` em blocos irmãos, cada qual com seu descritor. `offset` é STATIC de módulo com escopo 48. |
| Nested | 2 | 2 | 1 | O bloco interno lê `saved` e seu parâmetro `own`. O bloco externo contém e emite o descritor de `saved`. |
| Outer-param | 2 | 2 | 0 | O Harbour encontrou o parâmetro no quadro pai e emitiu `E0005` (`HB_COMP_ERR_OUTER_VAR`). A unidade retornou 1 e seus dois usos ficaram em abstenção. |
| Early | 1 | 3 | 0 | Uma busca com ocorrência e duas auxiliares. O quadro sofreu `rewind` na passagem 1 e `stop` na 2. O uso físico ficou sem vínculo efetivo e com acesso `?`. |
| dbedit, unidade inteira | 2 | 2 | 1 | Dois blocos registrados, com usos de variável no bloco da linha 97. |

Nenhuma expressão teve resolução adicional no recorte medido. Em
Escape, as duas consultas a `saved` são ocorrências físicas distintas.
Em Early, as buscas auxiliares aumentam a contagem de eventos, com
uma única ocorrência física registrada.

O Harbour intacto produziu `18,19;16,26;37,27;38,78;42` na fixture
original e na renomeada. Escape devolveu os dois primeiros valores
depois que a fábrica retornou. Nos irmãos, as leituras iniciais foram
`16,26`. Após escrever em um par, os leitores deram `37,27`. Após
escrever no outro, deram `38,78`, com argumento de leitura 3 em ambos.
Isso comprova compartilhamento de estado dentro de cada par e
independência entre chamadas da fábrica nos valores observados. A
avaliação do bloco aninhado retornou 42. O controle de renomeação
alterou apenas a declaração e o uso do primeiro `same`. A troca
artificial dos IDs dos parâmetros homônimos gerou dois erros e
preservou quatro acertos no gabarito dos irmãos. Remover a inserção
do descritor de `saved` gerou duas abstenções e preservou os outros
dois vínculos de Escape. [Gabarito](EXPERIMENTS.md)

## Validação e limites

Nos cinco perfis positivos do gabarito principal houve cobertura e
precisão de **20/20 declarações**, **24/24 vínculos** e **24/24 acessos**.
Dezoito desses usos estão em blocos e seis estão fora. No recorte de
blocos aferido houve zero extras, omissões e atribuições incorretas.
As duas abstenções da unidade inválida e a da passagem descartada
foram verificadas separadamente.

A, B e C coincidiram em **11 perfis** no status e na presença, tamanho,
SHA-256 e bytes de stdout, stderr, PPO, PPT e C. B e C também
coincidiram nos retornos do PP e nos registros anteriores do lexer,
funções, variáveis e STATICs. A comparação da trilha de origens
desconsiderou somente o marcador de reutilização do alocador herdado.
As duas rodadas produziram dados publicados idênticos, com 869 arquivos
ignorados conferidos no checkout original. [Hashes e paridade](results/observations.json) · [Duas rodadas](results/repeat.json)

Em Alert, os sete usos de `s_lNoAlert` conservaram os vínculos, com
quatro R e três W. No perfil `sem-undoc`, as oito linhas do gabarito
ficaram fora do PP ativo. O perfil original e `sem-undoc` preservaram
`RW, ?, R` em `alert.prg:113`. O controle do 09 conservou os papéis
de duas ocorrências fundidas. O controle do 08 preservou 32 rotinas
explícitas em `tgetlist.prg`, a origem composta de
`HBGetList_ReadModal` e o auxiliar de inicialização.

A cobertura se limita às ações e aos geradores instrumentados. A
origem suplementar da chave cobre tokens diretos lidos de arquivo
quando o PP fornece offset físico. Chaves produzidas sem essa
evidência permanecem com lacuna. Referências passadas a chamadas
conservam efeito indeterminado quando falta prova de consumo. A
avaliação avançada de macros, a análise de chamadas e a identidade
de objetos de execução estão fora da medição. `HB_P_PLUSEQ` segue
pendente. O menor teste seguinte é uma fixture de atribuição simples
em um bloco estendido que declara um LOCAL e tem um parâmetro
próprio, para aferir a identidade até a cópia do corpo já gerado.

Configuração declarada pelo operador — **GPT-6.2 Sol**, reasoning effort
**Medium**, speed **Standard**, **sem subagentes**.

```bash
experiments/upstream-intelligence/12-codeblock-captures/reproduce.sh
python3 -B experiments/upstream-intelligence/12-codeblock-captures/hbcapture.py src/rtl/dbedit.prg original block-line 97
python3 -B experiments/upstream-intelligence/12-codeblock-captures/hbcapture.py src/rtl/dbedit.prg original uses 20
```

[Base e versões](BASE.md) · [Consultas por posição](README.md)
