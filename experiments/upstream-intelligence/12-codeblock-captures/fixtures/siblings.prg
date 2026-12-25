STATIC offset := 5

FUNCTION Pair( seed )
   LOCAL shared := seed
   RETURN { {| same | shared := same }, ;
            {| same | shared + same + offset } }
