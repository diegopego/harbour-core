#ifndef HB_DEMO_BLOCOS_CH
#define HB_DEMO_BLOCOS_CH

#define PP_PILHA VAZIA

#xcommand BEGIN SEQUENCE => ; PP_ENTRAR ANONIMO, PP_PILHA
#xcommand BEGIN SEQUENCE NAMED <!nome!> => ; PP_ENTRAR <nome>, PP_PILHA
#xcommand PP_ENTRAR <!n!>, <resto,...> => ;
   #undef PP_PILHA ; #define PP_PILHA CORPO, <n>, <resto> ; <@> BEGIN SEQUENCE

#xcommand ESTADO => ; PP_MOSTRAR PP_PILHA
#xcommand PP_MOSTRAR VAZIA => #error ESTADO fora de bloco
#xcommand PP_MOSTRAR <!fase!>, <!n!>, <resto,...> => OutStd( #<n>, #<fase>, hb_eol() )

#xcommand RECOVER [USING <!v!>] => ; PP_REC [USING <v>] : PP_PILHA
#xcommand PP_REC [USING <!v!>] : VAZIA => #error RECOVER sem BEGIN
#xcommand PP_REC [USING <!v!>] : <f: TRATAMENTO, FINAL>, <!n!>, <resto,...> => ;
   #error RECOVER invalido em <n> na fase <f>
#xcommand PP_REC [USING <!v!>] : CORPO, <!n!>, <resto,...> => ;
   #undef PP_PILHA ; #define PP_PILHA TRATAMENTO, <n>, <resto> ; <@> RECOVER [USING <v>]

#xcommand ALWAYS => ; PP_FINAL PP_PILHA
#xcommand PP_FINAL VAZIA => #error ALWAYS sem BEGIN
#xcommand PP_FINAL FINAL, <!n!>, <resto,...> => #error ALWAYS duplicado em <n>
#xcommand PP_FINAL <f: CORPO, TRATAMENTO>, <!n!>, <resto,...> => ;
   #undef PP_PILHA ; #define PP_PILHA FINAL, <n>, <resto> ; <@> ALWAYS

#xcommand END SEQUENCE => ; PP_SAIR ANONIMO, PP_PILHA
#xcommand END SEQUENCE NAMED <!nome!> => ; PP_SAIR <nome>, PP_PILHA
#xcommand PP_SAIR <!nome!>, VAZIA => #error END SEQUENCE sem BEGIN
#xcommand PP_SAIR <!nome!>, <!fase!>, <!n!>, <resto,...> => ;
   #xcommand PP_CONFERE <n> <n> => ; ;
   PP_CONFERE <n> <nome> ; ;
   #xuncommand PP_CONFERE <n> <n> => ; ;
   #undef PP_PILHA ; #define PP_PILHA <resto> ; <@> END SEQUENCE
#xcommand PP_CONFERE <!n!> <!nome!> => #error esperado <n> recebido <nome>

#xcommand VERIFICAR BLOCOS => ; PP_VERIFICAR PP_PILHA
#xcommand PP_VERIFICAR VAZIA =>
#xcommand PP_VERIFICAR <!fase!>, <!n!>, <resto,...> => #error bloco aberto <n>
#endif
