PROCEDURE Main( cCLI, cProject, cState, cProfile, cUnit, cLine, cColumn, cNew )
   LOCAL cOutput := "", cError := "", nStatus

   IF PCount() != 8
      OutErr( "Uso: client HBCI PROJETO ESTADO PERFIL PRG LINHA COLUNA NOVO" + hb_eol() )
      ErrorLevel( 2 )
      RETURN
   ENDIF

   nStatus := hb_processRun( Quoted( cCLI ) + " --project " + Quoted( cProject ) + ;
      " --state-dir " + Quoted( cState ) + " --profile " + Quoted( cProfile ) + ;
      " rename-preview --at " + Quoted( cUnit ) + " " + Quoted( cLine ) + ;
      " " + Quoted( cColumn ) + " --to " + Quoted( cNew ), "", @cOutput, @cError )
   OutStd( cOutput )
   OutErr( cError )
   ErrorLevel( nStatus )
   RETURN

STATIC FUNCTION Quoted( cArg )
   RETURN '"' + StrTran( StrTran( cArg, Chr( 92 ), Replicate( Chr( 92 ), 2 ) ), ;
      '"', Chr( 92 ) + '"' ) + '"'
