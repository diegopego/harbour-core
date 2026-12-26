FUNCTION Introspect( formal )
   RETURN HB_PIsByRef( @formal )

FUNCTION SelfInit()
   LOCAL value := value + 1
   RETURN value
