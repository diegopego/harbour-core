# Contrato de evidência v1

`schema.sql` é a implementação executável do recorte. Os IDs inteiros do
SQLite são internos. Uma consulta retorna unidade, perfil, revisão, série e
localizador público. `PRAGMA user_version=1` identifica o esquema relacional.
Cada publicação mantém sua versão e seu próprio hash. O mesmo nome de
perfil em duas séries pode descrever coletas incompatíveis.

| Entidade | Identidade e conteúdo |
| --- | --- |
| Documento e revisão | Identificador do documento dentro do repositório ou do produtor virtual. Revisão é SHA-256 dos bytes e tamanho. Localizador físico é opcional. Um documento pode ter várias regiões de linguagem e participar de várias unidades e revisões. |
| Unidade, perfil e coleta | Unidade é a entrada lógica de uma invocação, com associação opcional ao documento. Perfil é a receita efetiva e ordenada, com nome de apresentação. Uma coleta referencia uma publicação, um localizador, a unidade, o perfil, o manifesto de entradas e o estado de compilação. |
| Dependência | Une coleta a revisão e papel de consumo. A prova registra os includes consumidos que foram publicados. Um coletor futuro registra nome pedido, arquivo resolvido, ordem de diretórios, diretório de origem, resolução via callback, tentativas e resultado da busca. |
| Configuração de build e ligação | A prova guarda receita, ordem, objetos, configuração e ligação em `build`, com seleção por par ligação/entrada. Produção pode separar configuração reutilizável de execuções de link por identidade dos insumos e produto. |
| Ocorrência física | Documento, revisão e intervalo com linha e coluna quando verificáveis. Uma ocorrência pode contribuir várias vezes para o mesmo resultado ou para resultados diferentes. |
| Token, expansão e contribuição | Token entregue é um fato da coleta. Uma contribuição guarda ordinal, faixa de bytes produzidos, raiz, cadeia, sítio opcional e motivo da lacuna. Os adaptadores preservam componentes nas ordens publicadas, inclusive se têm a mesma raiz. Os elos nativos de cópia, fusão e concatenação podem vir no payload ou ser recuperados na publicação. |
| Semântica observada | Expressão nativa, evento de resolução, símbolo, declaração, função proprietária, bloco e captura são entidades distintas. No recorte, tipos consultados são fatos e arestas. Estruturas ainda sem consulta própria, como símbolos do 15 e fusões do 11, ficam no registro estruturado com localizador. |
| Camadas C | C fonte com região física, invocação de macro, C gerado com slot e declaração emitida, objeto, relocação, archive e membro têm papéis separados. Identidade de build decide a seleção. O mesmo objeto de Bridge é reutilizado nas duas ligações. |

## Identidades e coordenadas

Endereços, slots, sequências e nomes valem dentro do namespace de quem
produziu cada registro. Arestas materializadas são restritas à coleta,
exceto as de uma coleta para catálogo da mesma publicação, como artefatos
C e candidatos. O namespace nativo completo em produção é execução,
unidade, perfil, família de entidade e identidade local com ciclo de vida.
A identidade reproduzível da evidência inclui publicação, versão, hash e
ponteiro JSON. Duas coletas podem compartilhar documento, revisão e sítio
físico sem fundir objetos nativos. Uma edição gera nova revisão, e a prova
não inventa correspondência persistente de identidades através dela.

Intervalos físicos são bytes `[início,fim)`, com origem zero, na revisão
exata. Linhas e colunas são um-based e seguem os bytes do arquivo com LF
como separador. Tab conta um byte e um caractere multibyte ocupa várias
colunas de bytes. CR em CRLF pertence aos bytes do arquivo. O PP e o editor
podem normalizar quebras, BOM, espaços ou codificação. Qualquer conversão
exige mapa explícito e revisão correspondente. O importador compara os
bytes do intervalo quando a revisão física coincide. Coordenadas ausentes
permanecem nulas quando a fonte exata não está acessível. `bytes` em
`encoding` indica encoding não declarado. Os valores expandidos usam a
codificação da evidência, frequentemente representada em hexadecimal.

## Estados e extensão do manifesto

- Estado de coleta válida, inválida ou incompleta é independente do estado
  de revisão histórico, desatualizado ou atual comprovado. O importador
  rejeita lote incompleto. A unidade historicamente inválida é registrada
  com diagnóstico e sem projetar fatos positivos.
- Uma relação é confirmada, parcial, desconhecida ou fora de cobertura.
  Estados de consulta incluem inativo sob perfil comprovado e sem
  observações no recorte. Acesso `?` não reduz a prova da declaração.
  Uma resposta vazia não estabelece ausência global nem autoriza renomear.
- Chamadas, tomada de referência, envio, código emitido para instalação,
  ausência de definição local, alvo dinâmico, candidato, fornecedor
  selecionado e efeito de execução têm categorias independentes. A prova
  conserva como execução apenas a registrada nas ligações de controle do 15.
- Os manifestos 11–15 são parciais. `compatible` compara dependências e
  alterações injetadas e conserva o rótulo histórico. `current` abstém em
  todos os casos desta amostra, inclusive quando todos os hashes observáveis
  coincidem. Um novo arquivo em diretório prioritário pode sombrear o
  include medido com todos os hashes anteriores intactos.
- A receita futura integra argv ordenado, cwd, arquivos de resposta, ambiente
  relevante, ordem de includes, defines e alterações, regras embutidas e
  externas, variantes do compilador e do observador, encoding, snapshots do
  PP e dependências resolvidas. Formatos de objetos e identificadores de
  relocação são dados do adaptador, com versão, plataforma e toolchain.

## Provas de extensibilidade

1. **C emitido, C nativo e regiões embutidas.** `-gc0`, `-gc1`,
   `-gc2` e `-gc3` selecionam compacta, normal, verbosa e C real.
   `-gh` produz HRB, e `-gd` lista dependências. `hb_pp_PragmaDump`
   recebe `#pragma BEGINDUMP/ENDDUMP`; `hb_pp_hb_inLine` recebe
   `hb_inLine(...) { ... }` com o suporte de `-ki`. `genc.c` grava
   os trechos provenientes do PRG no C emitido. O C nativo de `gtfunc.c`
   tem sua própria unidade C. O checkout também comprova assembly inline
   GNU C em `include/hbatomic.h`, ramo fallback `HB_CPU_X86` ou
   `HB_CPU_X86_64` e contador de 32 bits, com `lock; incl/decl`.
   O mecanismo é assembly dentro da unidade C, condicionado à toolchain e
   arquitetura. Uma eventual entrada assembly separada via build externo
   pode ser outra região ou unidade com produtor, mas não foi testada aqui.
   [Opções](../../../doc/en/compiler.txt) · [Callbacks](../../../src/compiler/ppcomp.c#L76) · [Geração](../../../src/compiler/genc.c#L168) · [Assembly](../../../include/hbatomic.h#L127)
2. **Texto em execução.** `HB_COMPILEBUF` recebe os argumentos de
   compilação e devolve buffer. `HB_COMPILEFROMBUF` fornece texto como
   entrada a `hb_compMainExt`. Na rota observada no fonte, `hb_compCompile`
   chama `hb_pp_inBuffer` com `strlen`. O documento virtual deve guardar
   os bytes efetivamente aceitos, gerador, configuração e ID de execução,
   com ciclo separado de compilação, carga, execução e descarte. `HB_HRBLOAD`,
   `HB_HRBDO` e `HB_HRBUNLOAD` são etapas próprias. Macrocompilação usa
   `hb_macroCompile` e `hb_macroParse`. Eval invoca um bloco ou outra
   representação avaliada pela VM, e o codeblock é um valor executável.
   A leitura do fonte fundamenta o modelo sem executar texto dinâmico.
   [APIs de compilação](../../../src/compiler/hbcmplib.c#L212) · [Entrada PP](../../../src/compiler/hbmain.c#L4271) · [Ciclo HRB](../../../src/vm/runner.c#L726)
3. **Macroblocks e detached locals.** O 12 comprovou `pDetached` para
   bloco comum. `HB_MACROBLOCK` passa por `hb_macroBlock` e chama
   `hb_codeblockMacroNew`, que põe `pSymbols=NULL`, `uiLocals=0`
   e `pLocals=NULL` e preserva metadados de frame e statics indicados
   no código. A hipótese do operador sobre outras formas de macroblock e
   detached locals precisa de observação por caminho. É preciso ligar a
   seleção na macrocompilação, símbolos efetivamente gerados, construção do
   bloco e acessos quando a VM o executa. A captura do 12 não demonstra
   captura lexical equivalente por essa API.
   [Construtor macro](../../../src/vm/macro.c#L829) · [Objeto na VM](../../../src/vm/codebloc.c#L233) · [Bloco comum](../../../src/vm/hvm.c#L7156)
4. **PP contextual.** `hb_compInitPP` instala callbacks, regras, defines e
   base padrão. `hb_pp_includeFile` empilha a entrada resolvida e
   `hb_pp_includeClose` a desempilha. As diretivas de definição e remoção
   alteram listas de regras. `hb_pp_reset` limpa estado condicional,
   operadores e regras não padrão entre compilações; as regras da base são
   distinguidas por `hb_pp_setStdBase`. A identidade de regra precisa de
   intervalo de validade contextual, ordinal, definição/remoção/retorno à
   base e relação com as entradas. Sair de um include não equivale a
   restaurar automaticamente todas as definições. O mesmo CH pode
   comportar-se de modo distinto pelo estado de entrada e pelas regras
   aplicadas antes dele.
   [Inicialização](../../../src/compiler/ppcomp.c#L394) · [Include](../../../src/pp/ppcore.c#L5148) · [Reset](../../../src/pp/ppcore.c#L5616)
5. **Exemplo executável sintético.** `synthetic()` cria um documento sem
   caminho, duas regiões Harbour/C, duas unidades que compartilham a
   entrada, dois contextos de define na mesma unidade e outra revisão.
   Quatro coletas repetem o ID local 1. Uma aresta cruzada é rejeitada.
   O banco de contrato sintético vive separado do banco de observações.
   [Teste](test_index.py)
