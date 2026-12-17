DECLARE Momento( x ) AS TIMESTAMP
DECLARE Dia( x ) AS DATE

PROCEDURE Main()
   LOCAL instante := t"2026-12-17 12:00:00"
   LOCAL data := 0d20261217
   LOCAL erro
   OutStd( ValType( Momento( instante ) ), ValType( Dia( data ) ), hb_eol() )
   BEGIN SEQUENCE WITH {| e | Break( e ) }
      Momento( data )
   RECOVER USING erro
      OutStd( erro:subCode, erro:description, hb_eol() )
   END SEQUENCE
   BEGIN SEQUENCE WITH {| e | Break( e ) }
      Dia( instante )
   RECOVER USING erro
      OutStd( erro:subCode, erro:description, hb_eol() )
   END SEQUENCE
   RETURN

FUNCTION Dia( x )
   RETURN x

FUNCTION Momento( x )
   RETURN x
