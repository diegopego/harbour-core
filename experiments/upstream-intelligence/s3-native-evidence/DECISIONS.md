# S3 · Decisões e experimentos

* Um evento privado junto a aCommand (hbmk2.prg 6207) conserva aTO_DO,
  aCommand, l_aC_TO_DO e lDONTEXEC. Plano com -traceonly, uma tarefa.
  Execução confirmada por retorno zero, produtos da tarefa, argv e
  status reais de GCC e depfile de ld. Sem reparsing de shell. A parada
  96 nos pontos HBC_Find e HBC_ProcessOne impede aceitar inclusive
  pacote ausente. O recorte exige revisão de segurança do HBP antes
  da execução. O evento não é uma auditoria de syscalls.
* Um wrapper em PATH sozinho não observa o compilador Harbour integrado.
  Em hbtest, o plano também não contém o C extra criado por getFirstFunc
  (hbmk2.prg 6320 e 12026). A implementação oficial lê seu C gerado
  para escolher o início. O ramo nm é de outro tipo de entrada. Usar
  lista real de GCC e conferir todos os objetos, inclusive o auxiliar.
  A primeira comparação acusou -lgpm ausente na variante. Habilitar
  HB_HAS_GPM conforme utils/hbmk2/Makefile e decisão oficial 6712.
  GCC e ld continuam escolhendo opções internas, bibliotecas e símbolos.
* O C indexado e o original divergiram no comentário de revisão. A
  comparação integral de objetos recompilados em -c evita filtrar
  comentários e interpretar -E. C externo tem dependências e participação,
  sem associação a declarações Harbour. sizeof e offsetof no GCC com
  as flags reais e hbvmpub.h medem a tabela. A coluna slot vem do
  observador ABI 16. Não se constroem nomes C por convenção.
* ELF final sozinho perde a identidade do objeto. Não havia pyelftools
  nem headers de libelf. Usar a ABI GElf da libelf.so.1 instalada.
  Antes de uma ligação adicionar com GNU objcopy símbolos locais nos
  pontos exatos da tabela e das funções globais .text. A identidade
  do marcador vem da transformação de um objeto particular. Nenhuma
  decisão por ordem de entrada. Conferir tabela no ELF resultante,
  relocação absoluta RELA no objeto, R_X86_64_RELATIVE sobre o slot
  no PIE, definição global final e igualdade com o marcador definido
  na mesma contribuição. Múltiplos provedores diretos não provam
  seleção. Archives não recebem marcadores. Controle separado com
  hbmk2 normal no mesmo caminho, argv iguais descontando -MD e
  --dependency-file, objetos anteriores à intervenção idênticos e
  mesmas seções SHF_ALLOC (nome, endereço, flags, tamanho e conteúdo,
  exceto nota de build-id). O controle não fornece seleção.
* Custos de manutenção são a posição do patch, a ABI GElf, o recorte
  GNU PIE, dois links e armazenamento de ambos. Sem reconstrução
  de regras do linker ou simulação da VM. Só a consulta com recibo
  do link marcado pode dar o veredicto. A volta a N7 requer prefixo
  e estado próprios. Não usar seu resultado para automação S3.
