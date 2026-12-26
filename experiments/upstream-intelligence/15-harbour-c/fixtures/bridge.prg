PROCEDURE Main()
   LOCAL pProbe := @BridgeProbe()

   OutStd( hb_ntos( BridgeProbe() ) + "/" + ;
           hb_ntos( BridgeProbe() ) + "/" + ;
           IIF( ValType( pProbe ) == "S", "S", "?" ) + "/" + ;
           hb_ntos( CheckLocal() ) + Chr( 10 ) )
   RETURN

REQUEST HB_GT_STD
