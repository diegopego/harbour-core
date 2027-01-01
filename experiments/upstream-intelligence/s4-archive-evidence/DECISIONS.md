# S4.2 e S4.3

* O ELF do S3 conserva endereço e nome, sem identidade de membro.
  O índice GNU dá disponibilidade e o depfile identifica arquivos.
  Nenhum resolve sozinho a chamada. Sem headers locais de BFD. Evitar
  ABI interna de ld, mapa e inferência por ordem. Adicionar símbolos
  com objcopy como em S3 exigiria tratar deslocamentos e regeneração
  do índice do archive. GNU ld --remap-inputs com caminho absoluto no
  ensaio de hbtest manteve o caminho original no depfile e zero marcas.
* Na mesma experiência, montagem privada de libhbrtl.a e substituição
  local experimental produziram 126 marcas no ELF e igualdade SHF_ALLOC
  segundo S3. Esses números são de exploração. O produto restringe
  as entradas e usa outra identidade. Não atribuir o controle normal.
* Opt-in por basename explícito no lib/linux/gcc do Core. Preservar
  as buscas de GCC e ld com Bubblewrap no mesmo caminho, cópia
  somente leitura. Três ligações. Original íntegra, controle S3 com
  marcas diretas e mesmas opções do terceiro link, produto observado.
  Controle só veta divergências. Mesmo argv GCC nos dois últimos,
  mesma sequência de dependências, mesmos símbolos não locais,
  seções alocadas iguais nas três exceto nota de build-id. Exigir
  comparação dos objetos do controle e da geração como em S3.
* GNU ar32 comum de nomes curtos, confiável, sem reconstrução.
  Offset do cabeçalho discrimina instâncias até com nomes repetidos.
  A cópia tem exatamente os mesmos bytes exceto 20 bytes reservados
  para intervenção em cada registro ELF elegível. Índice, ordem,
  atributos do archive, comprimentos, strings, globais, flags e
  relocações preservados. STT_FILE local absoluto sem referência
  torna-se STT_NOTYPE local na base da contribuição .text. st_size
  transporta etiqueta inteira de 61 bits. Ler JSON sem arredondar.
  Perde-se metadado de arquivo local, muda a tabela de símbolos e
  ferramentas podem mostrar tamanho artificial. Não distribuir o ELF.
* Sem marca, extração desconhecida. Com marca, exigir ainda função
  global forte, extensão contida, sem alias de função na entrada,
  mesmo símbolo, tamanho e endereço da definição final demonstrada
  pela dupla de relocações. Endereço = base observada + st_value
  original na mesma seção. Uma única correspondência. Limitado ao
  GNU ld padrão, sem ICF, LTO, scripts personalizados, relaxamento
  que reordene código, wrapping, versões ou entradas hostis. Descarte,
  seção própria ou fraqueza não ganham prova. Nada de fonte por
  STT_FILE, invocação, registro ou VM. A montagem não certifica que
  outro link extraiu o mesmo membro, ainda que o código seja igual.
