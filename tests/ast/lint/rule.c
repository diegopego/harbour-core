/* Separate translation unit to measure an ordinary function pointer without LTO. */
int lintPreferExplicit( void * cargo, char spelling )
{
   ( void ) cargo;
   return spelling == '=';
}
