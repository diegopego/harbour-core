#define ROUTE First
#undef ROUTE
#ifdef RIGHT_SIDE
#define ROUTE Fixed
#else
#ifdef HB_COMPAT_C53
#define ROUTE Twice
#else
#define ROUTE Other
#endif
#endif
#define STEP ROUTE
#xtranslate APPLY <v> => STEP( <v> )
