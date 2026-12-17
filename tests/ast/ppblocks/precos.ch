#ifndef HB_DEMO_PRECOS_CH
#define HB_DEMO_PRECOS_CH
#define PP_PRECOS VAZIA

#xcommand COM PRECO <!fn!> => ; PP_EMPILHAR <fn>, PP_PRECOS
#xcommand PP_EMPILHAR <!fn!>, <resto,...> => ;
   #undef PP_PRECOS ; #define PP_PRECOS <fn>, <resto>

#xcommand COTAR <valor> => ; PP_COTAR ( <valor> ), PP_PRECOS
#xcommand PP_COTAR ( <valor> ), VAZIA => #error COTAR fora de COM PRECO
#xcommand PP_COTAR ( <valor> ), <!fn!>, <resto,...> => OutStd( <fn>( <valor> ), hb_eol() )

#xcommand FIM PRECO => ; PP_DESEMPILHAR PP_PRECOS
#xcommand PP_DESEMPILHAR VAZIA => #error FIM PRECO sem abertura
#xcommand PP_DESEMPILHAR <!fn!>, <resto,...> => ;
   #undef PP_PRECOS ; #define PP_PRECOS <resto>

#xcommand VERIFICAR PRECOS => ; PP_CONFERIR PP_PRECOS
#xcommand PP_CONFERIR VAZIA =>
#xcommand PP_CONFERIR <!fn!>, <resto,...> => #error falta FIM PRECO para <fn>
#endif
