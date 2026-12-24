#ifdef REPEAT
   #xtranslate APPLY( <arg> ) => ( ( <arg> ) + ( <arg> ) + LeftHit() )
#else
   #xtranslate APPLY( <arg> ) => ( ( <arg> ) + RightHit() )
#endif
