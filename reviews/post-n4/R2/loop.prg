FUNCTION LoopR(xs)
   LOCAL item
   FOR EACH item IN xs
      IF item != NIL
         RETURN item:__enumIndex()
      ENDIF
   NEXT
   RETURN 0
