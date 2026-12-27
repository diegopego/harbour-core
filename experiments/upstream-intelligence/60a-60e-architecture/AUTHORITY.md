# Autoridade e vida útil

| Fato | Produtor e consumidor | Transporte, perda e invalidação |
|---|---|---|
| Posição física e expansão | src/pp/ppcore.c e src/compiler/hblex.c alimentam harbour.y. O patch de A observa tokens e expansões | Fluxo TSV da ABI 9 e SQLite. A linha do P-code sozinha perde origem composta. Mudanças em PRG, CH e defines invalidam a associação |
| Binding | harbour.y, hbexprb.c e hbmain.c resolvem declaração, função, escopo e slot. genc.c usa a tabela de símbolos | Nome, escopo e slots persistidos por unidade. Binding dinâmico continua aberto. Alteração de interface ou receita invalida |
| Limite e redução de instruções | hbmain.c fecha funções, fixa slots de PARAMETERS, executa hbopt.c e hbdead.c, depois ajusta frames e emite C ou HRB | O observador A percorre o P-code final com hb_compPCodeSize. A razão da eliminação e a expressão original exigem observação anterior |
| Pilha, saltos, retorno | hvm.c define efeitos da VM e uso do registrador de retorno. A normaliza operandos no observer.c e monta fluxo em value_flow.py | Saltos emitidos são autoridade sobre candidatos ao CFG. União de conjuntos e fila de ponto fixo são algoritmos gerais. Tabela de efeitos, frame, aridade e convenções DO pertencem à semântica Harbour e podem divergir |
| Referências | Emissor e VM distinguem referência local, referência de função, bloco e captura | A registra criação e alguns usos. Identidade de armazenamento e efeitos indiretos continuam parciais |
| Seleção | genc.c gera inicializadores de símbolos. Compilador C e linker resolvem referência, relocação e provedor. VM pode resolver externals dinamicamente | Produto, objetos e mapa de link têm vida distinta. Mudanças de ordem, biblioteca, perfil ou produto invalidam seleção. Nome público sozinho é candidato |
| Índice e consulta | HBCI transport.py, project.py e value_flow.py | O índice persiste gerações. A consulta reconstrói recorte e instancia chamadas. Fatos locais e seleção têm invalidação separável |

hb_compile(), hb_compilebuf() e hb_compilefrombuf() em src/compiler/hbcmplib.c iniciam o frontend oficial e podem retornar produto em memória. No build nativo, utils/hbmk2/hbmk2.prg coordena o executável Harbour, o compilador C e o linker, suporta HBP, HBM, HBC, dependências incrementais e jobs. O Make do Core é outro coordenador e preserva suas próprias regras. Integração ao frontend reaproveita estruturas antes da destruição, mas um percurso final do P-code é trabalho adicional dentro da compilação.
