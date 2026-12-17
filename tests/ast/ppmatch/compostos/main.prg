#include "dominio.ch"

PROCEDURE Main()
   LOCAL clienteAtual := NOVO Cliente( "Ana", 21 )
   LOCAL a := NOVO Resultado Sucesso( NOVO Situacao Ativo( clienteAtual ) )
   LOCAL b := NOVO Resultado Sucesso( NOVO Situacao Suspenso() )
   LOCAL c := NOVO Resultado Falha( "erro" )
   OutStd( Descrever( a ), Descrever( b ), Descrever( c ), hb_eol() )
   RETURN
