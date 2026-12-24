STATIC FUNCTION Tick()
   s_cCalls += "T"
RETURN Len( s_cCalls )

STATIC FUNCTION LeftHit()
   s_cCalls += "L"
RETURN Len( s_cCalls )

STATIC FUNCTION RightHit()
   s_cCalls += "R"
RETURN Len( s_cCalls )

STATIC FUNCTION LeftAlt()
   s_cCalls += "A"
RETURN Len( s_cCalls )
