PROCEDURE Main( cCLI, cProject, cState, cProfile, cUnit, cLine, cColumn )
   LOCAL cOutput := "", cError := "", nStatus

   IF PCount() != 7 .AND. PCount() != 5
      OutErr( "Uso: client HBCI PROJETO ESTADO PERFIL (PRG LINHA COLUNA | ID)" + hb_eol() )
      ErrorLevel( 2 )
      RETURN
   ENDIF

   nStatus := hb_processRun( Quoted( cCLI ) + " --project " + Quoted( cProject ) + ;
      " --state-dir " + Quoted( cState ) + " --profile " + Quoted( cProfile ) + ;
      " call-relations " + iif( PCount() == 5, "--id " + Quoted( cUnit ), ;
      "--at " + Quoted( cUnit ) + " " + Quoted( cLine ) + " " + Quoted( cColumn ) ), "", @cOutput, @cError )
   OutStd( cOutput )
   OutErr( cError )
   ErrorLevel( nStatus )
   RETURN

STATIC FUNCTION Quoted( cArg )
   RETURN '"' + StrTran( StrTran( cArg, Chr( 92 ), Replicate( Chr( 92 ), 2 ) ), ;
      '"', Chr( 92 ) + '"' ) + '"'
