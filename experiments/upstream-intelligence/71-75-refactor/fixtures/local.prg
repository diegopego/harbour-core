PROCEDURE Main()
   LOCAL nStart := 21
#ifndef HB_COMPAT_C53
   LOCAL nTotal := 9
   OutStd( Str( nTotal ) )
#endif
   OutStd( "ação nStart ", Str( nStart + nStart ) ) // nStart
   RETURN
