// JSON client exercise. Only transport, no evidence decisions.
PROCEDURE Main( cInput )
   LOCAL xPage
   IF hb_jsonDecode( hb_MemoRead( cInput ), @xPage ) <= 0
      ErrorLevel( 2 )
      RETURN
   ENDIF
   OutStd( hb_jsonEncode( xPage ) )
   RETURN
