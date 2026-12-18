/* Internal benchmark context, owned by a single compiler invocation. */
#ifndef HB_LINTTEST_H
#define HB_LINTTEST_H
enum { OFF, FACTS, DIRECT, MODULE, BLOCK, WORKER };

typedef struct
{
   char * file;
   int line;
   HB_SIZE column;
   char spelling;
} SITE;

typedef struct
{
   int mode;
   SITE * sites;
   HB_SIZE origins, count, unknown;
   HB_SIZE * ids;
   char * values;
   int ( * rule )( void *, char );
   void * block;
} RUN;

#endif
