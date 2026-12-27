# Decisões do Ciclo 4

## 36–37

A busca automática usa a tabela de símbolos dos archives que a receita experimental já pode oferecer ao linker. O resultado do `nm` fundamenta a candidatura. A seleção exige relocação do chamador, trace, mapa e símbolo do executável. Um membro selecionado pode continuar sem caminho físico C comprovado. Preserve a origem e o identificador do membro. A lista de archives experimentais continua limitada ao ambiente Linux/GCC e aos insumos explícitos.

## 38

A rota convencional leva o número de parâmetros e a tabela de capturas no descritor consumido por `hb_vmPushBlock`. `hb_codeblockNew` desvincula os locais da duração do frame e pode reusar a tabela anterior no bloco interno. O compilador de macros usa `src/macro/macrolex.c`, `macro.y` e `macroa.c`/`macrob.c` com as expressões compartilhadas. `hb_macroGenPushVar` procura parâmetros do macroblock antes de emitir acesso dinâmico. `hb_macroCodeBlockEnd` emite tamanho, aridade e corpo, sem tabela de capturas lexicais do PRG hospedeiro. A VM encaminha `HB_P_MPUSHBLOCK[LARGE]` para `hb_vmPushMacroBlock` e `hb_codeblockMacroNew`. A função `HB_MACROBLOCK` também usa o último construtor por uma entrada distinta. O caminho `hb_macroSetGetBlock` fabrica P-code para acesso dinâmico a campo ou MEMVAR com uma operação de leitura/escrita, sem tabela léxica.

A execução controlada confirma captura convencional e acesso à PRIVATE ativa. A hipótese de que o texto usado no teste capturaria o LOCAL hospedeiro foi refutada para essa rota e entrada. O erro surge ao avaliar o bloco já construído. Uma hipótese sobre outros caminhos que misturam macros e blocos convencionais precisa de controles próprios.

## 39–40

O comando dinâmico usa somente as fixtures distribuídas e exige habilitação explícita. Marcas de programa e APIs públicas mostram o que aconteceu naquela sessão. O ensaio registra hashes do compilador e archives usados e a origem local pré-existente desses produtos. As fontes oficiais conferidas têm identidade independente. Uma lista de símbolos do HRB é uma observação da API depois da carga. A marca de descarga comprova retorno da chamada, com efeitos posteriores sem observação específica. A consulta estática conserva snapshot, build e razões de parada.

## Complemento

O plano hbmk2 preserva as etapas nativas obtidas por `-traceonly`. O
replay usa somente o subconjunto de GCC aceito e liga os C do HBP como
objetos. O build experimental conserva sua própria seleção e não é uma
afirmação sobre o executável original do HBP.

Para membros sem coordenadas DWARF, a prova opcional do RTL distingue
reconstrução exata e compilação de diagnóstico. A coordenada só é
apresentada se o membro original for reproduzido byte a byte e o símbolo
e os bytes de sua seção coincidirem na variante de diagnóstico.

O controle de despacho associa os marcadores de corpo a um único envio
síncrono e ao mesmo hash e linha da ocorrência estática. Isso mantém
observáveis distintos para o corpo marcado, o frame da VM e a ordem de
envios, inclusive a entrada aninhada via SUPER.

## P-code final e VM privada

O deslocamento de compilação acompanha as remoções em pontos onde o
compilador real modifica o buffer. A verificação final usa o próprio opcode
e o slot de símbolo. Chamadas em blocos embutidos e instruções descartadas
podem ficar com a posição de emissão como última evidência. O armazenamento
de fatos existentes continua legível a partir dos protocolos anteriores.

O modo explícito `--trace-vm` vincula o C gerado pela coleta à VM privada.
O adaptador registra o PC de HB_P_PUSHFUNCSYM, o slot, a chamada calculada,
a seleção após hb_objGetMethod e a entrada no corpo marcado. As duas
últimas ocorrências são validadas em ordem na mesma saída de instrumentação.
O identificador é local à sessão e ao envio síncrono da fixture.

### Transporte dos eventos da VM

A instrumentação da VM privada emite os registros `hbci-pcode`,
`hbci-select` e `hbci-enter` em stderr, em linhas com campos separados
por espaços. O adaptador usa o ordinal do envio para ligar os registros
às marcas da fixture em stdout. Confere símbolo, slot e offset com o
P-code final observado e exige que cada entrada tenha uma seleção
anterior. Registros inválidos ou inesperados causam erro. Uma cadeia
incompleta fica com o elo de correlação pendente.

O formato depende da gramática implícita dos campos e do uso exclusivo
de stderr durante o ensaio. Diagnósticos misturados aos eventos podem
interromper a leitura. Os registros carregam o ordinal local, enquanto
o resultado da CLI associa a sessão e a identidade dos artefatos. O
fluxo síncrono permite essa associação no recorte atual.

Uma evolução possível é um canal dedicado com registros estruturados,
por exemplo JSON Lines, e um cabeçalho com versão do esquema, identidade
da sessão, build e produto compilado. Tipos de evento explícitos,
sequência monotônica e identificadores de envio e de seleção permitiriam
validar ordem, lacunas e pares seleção–entrada. Um registro de fim de
sessão permitiria detectar truncamento. A migração exigiria definir o
tratamento de versões incompatíveis e registros inválidos e comparar a
projeção das mesmas fixtures. Uma investigação futura de concorrência
exigiria identidade de thread e regras explícitas de correlação.

O protocolo transportaria observações produzidas nos mesmos pontos da
VM. As marcas da fixture continuariam servindo como controle de contexto
e resultado. A seleção, o opcode e o slot continuariam vindo da
instrumentação.
