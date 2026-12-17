#ifdef COM_TAXA
   #define Transporte Taxa
#endif
#define TOTAL PrecoBase()
#xcommand SOMAR <!fn!> => ; GUARDAR ( TOTAL + <fn>() )
#xcommand GUARDAR <expr> => #undef TOTAL ; #define TOTAL <expr>
SOMAR Frete
