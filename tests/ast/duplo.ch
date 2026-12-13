#ifdef AS_TEXT
   #xcommand HBTEST DUPLO <x> => QOut( <x>, <"x"> )
#else
   #xcommand HBTEST DUPLO <x> => QOut( <x>, <x> )
#endif
