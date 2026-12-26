#include "shared.ch"

FUNCTION Beta( n )
RETURN LocalOnly( n )

STATIC FUNCTION LocalOnly( n )
RETURN n + STEP
