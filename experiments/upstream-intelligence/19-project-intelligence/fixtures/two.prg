#include "project.ch"

FUNCTION ProjectTwo()
   IF PROJECT_BRANCH
      RETURN ProjectOne() + RepeatedStatic()
   ENDIF
   RETURN 0

FUNCTION AmbiguousProvider()
   RETURN 20

STATIC FUNCTION RepeatedStatic()
   RETURN 30
