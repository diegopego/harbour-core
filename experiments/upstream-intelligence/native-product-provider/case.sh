# Run with bash, fresh destination and absolute hbmk2.
set -eu
mkdir "$1"
cd "$1"
cat >main.prg <<'PRG'
PROCEDURE Main()
   LOCAL b := 1
   LOCAL a := MyFunc( b )
   ? a + 20
   RETURN
PRG
cat >middle.prg <<'PRG'
FUNCTION MyFunc( p )
   LOCAL x := MyFunc1( p )
   RETURN x
PRG
cat >leaf.prg <<'PRG'
FUNCTION MyFunc1( p )
   RETURN p + 1
PRG
printf 'main.prg\nmiddle.prg\nleaf.prg\n' >app.hbp
for n in 1 2; do
  mkdir "v$n"
  sed "s/+ 1/+ $n/" leaf.prg >"v$n/leaf.prg"
  "$2" -quiet -run- -hblib "-ochoice$n" "v$n/leaf.prg"
done
printf 'libs=choice1 choice2\n' >choice.hbc
cat >pair.prg <<'PRG'
#include "hbclass.ch"
DECLARE Nebula Distant()


FUNCTION Main()
   LOCAL ref := @MyFunc1()
   RETURN MyFunc1( 3 ) + MyFunc1( 4 )
PRG
printf -- '-%s\npair.prg\nchoice.hbc\n' w3 >pair.hbp
