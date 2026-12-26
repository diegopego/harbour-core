#include "project.ch"

FUNCTION ProjectOne()
   LOCAL pReference := @ProjectTwo()
   IF PROJECT_BRANCH
      RETURN ProjectTwo() + RepeatedStatic()
   ENDIF
   RETURN NoProvider() + AmbiguousProvider()

STATIC FUNCTION RepeatedStatic()
   RETURN 10
