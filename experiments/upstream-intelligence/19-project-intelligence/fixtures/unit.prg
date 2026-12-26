#include "unit.ch"

STATIC module_value := 1, global_array[ 2 ]

FUNCTION Entry( seed )
   STATIC module_value := 2
   LOCAL value := seed, shadow, nested, fn, extended
   value += Helper( value )
   value := value + seed
   ++value
   value--
   shadow := {| value | Helper( value ) }
   nested := {|| {| item | Helper( value + item ) } }
   fn := @Helper()
   DO Worker WITH value
   ExternalSink( @value, fn, shadow, nested )
   extended := {| item |
      item += value
      RETURN Helper( item )
   }
   RETURN module_value + ModuleReader() + JOIN( local, callee )()

STATIC FUNCTION Helper( item )
   RETURN item * 2

STATIC PROCEDURE Worker( input )
   input := input + 1
   RETURN

FUNCTION ModuleReader()
   RETURN module_value + MODULE_READ + global_array[ 1 ]

STATIC FUNCTION JOIN( local, callee )()
   RETURN 0
