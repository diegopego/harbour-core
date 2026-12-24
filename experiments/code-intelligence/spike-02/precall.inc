#if defined( HB_AST_HOOK_TEST ) && ! defined( HB_MACRO_SUPPORT )
      /* Observation only. Resolve the target after collecting declarations. */
      fprintf( hb_compAstStream,
               "{\"event\":\"earlyCall\",\"origin\":%lu,\"node\":%lu}\n",
               ( unsigned long ) pName->origin, ( unsigned long ) pName->astNode );
#endif
