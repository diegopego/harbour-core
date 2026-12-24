#include <stddef.h>
#include <stdio.h>
#include "hbapirdd.h"
int main(void)
{
   printf("RDDFUNCS=%zu pointer=%zu count=%zu seek=%zu reset=%zu RDDNODE=%zu pTable=%zu pSuperTable=%zu\n",
          sizeof(RDDFUNCS), sizeof(DBENTRYP_V), (size_t) RDDFUNCSCOUNT,
          offsetof(RDDFUNCS, seek), offsetof(RDDFUNCS, whoCares),
          sizeof(RDDNODE), offsetof(RDDNODE, pTable), offsetof(RDDNODE, pSuperTable));
   return 0;
}
