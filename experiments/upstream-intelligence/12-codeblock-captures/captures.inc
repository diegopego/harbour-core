#include "captures.h"

static UP09_ENTRY * up12_blocks, * up12_frames, * up12_parameters, * up12_instances, * up12_detached;
static unsigned long up12_block_id, up12_frame_id, up12_parameter_id, up12_instance_id, up12_detached_id;

static FILE * up12_stream( void )
{
   static FILE * stream;
   if( ! stream )
   {
      const char * path = getenv( "UP12_EVENTS" );
      stream = path ? fopen( path, "wb" ) : NULL;
      if( ! stream )
         exit( EXIT_FAILURE );
   }
   return stream;
}

PHB_EXPR up12_block( PHB_EXPR expr, unsigned long sequence )
{
   up09_remember( &up12_blocks, expr, ++up12_block_id );
   fprintf( up12_stream(), "block\t%lu\t%lu\n", up12_block_id, sequence );
   return expr;
}

PHB_EXPR up12_parameter( HB_COMP_DECL, PHB_EXPR block, const char * name, HB_BYTE type,
                         unsigned long sequence )
{
   /* Observe the link written by the native append, then follow the new object. */
   PHB_CBVAR * link = &block->value.asCodeblock.pLocals;
   PHB_EXPR result;
   while( *link )
      link = &( *link )->pNext;
   result = hb_compExprCBVarAdd( block, name, type, HB_COMP_PARAM );
   if( *link )
   {
      up09_remember( &up12_parameters, *link, ++up12_parameter_id );
      fprintf( up12_stream(), "parameter\t%lu\t%lu\t%lu\n", up12_parameter_id,
               up09_id( up12_blocks, block ), sequence );
   }
   return result;
}

static void up12_retire( UP09_ENTRY ** list, const void * object, const char * kind )
{
   unsigned long id = up09_forget( list, object );
   if( id )
      fprintf( up12_stream(), "%s\t%lu\n", kind, id );
}

void up12_end_parameters( PHB_CBVAR var )
{
   for( ; var; var = var->pNext )
      up12_retire( &up12_parameters, var, "end-parameter" );
}

static unsigned long up12_owner( PHB_HFUNC function )
{
   for( ; function; function = function->pOwner )
   {
      unsigned long id = up09_id( up09_functions, function );
      if( id )
         return id;
   }
   return 0;
}

void up12_start( HB_COMP_DECL, PHB_EXPR expr, int pass )
{
   PHB_HFUNC frame;
   hb_compCodeBlockStart( HB_COMP_PARAM, pass );
   frame = HB_COMP_PARAM->functions.pLast;
   up09_remember( &up12_frames, frame, ++up12_frame_id );
   fprintf( up12_stream(), "frame\t%lu\t%lu\t%lu\t%lu\t%d\n",
            up12_frame_id, up09_id( up12_blocks, expr ), up09_id( up12_frames, frame->pOwner ),
            up12_owner( frame->pOwner ), frame->iEarlyEvalPass );
}

static void up12_instance( PHB_HFUNC frame, PHB_HVAR variable, PHB_CBVAR parameter, int slot )
{
   unsigned long id = up09_id( up12_parameters, parameter );
   if( id )
   {
      up09_remember( &up12_instances, variable, ++up12_instance_id );
      fprintf( up12_stream(), "instance\t%lu\t%lu\t%lu\t%d\n", up12_instance_id, id,
               up09_id( up12_frames, frame ), slot );
   }
}

static void up12_capture( PHB_HFUNC holder, PHB_HVAR descriptor, PHB_HVAR declaration, int slot )
{
   up09_remember( &up12_detached, descriptor, ++up12_detached_id );
   fprintf( up12_stream(), "capture\t%lu\t%lu\t%lu\t%d\n", up12_detached_id,
            up09_id( up12_frames, holder ), up09_id( up09_locals, declaration ), slot );
}

static void up12_selected( HB_COMP_DECL, PHB_EXPR expr, PHB_HFUNC owner, PHB_HVAR original,
                           PHB_HVAR descriptor, PHB_HFUNC holder, int original_slot,
                           int slot, int scope, HB_BOOL inserted, int errors_before, const char * operation )
{
   PHB_HFUNC use = HB_COMP_PARAM->functions.pLast;
   unsigned long frame = up09_id( up12_frames, use );
   if( frame )
      fprintf( up12_stream(), "resolve\t%lu\t%lu\t%lu\t%lu\t%lu\t%lu\t%lu\t%lu\t%lu\t%lu\t%d\t%d\t%d\t%d\t%d\t%d\t%s\n",
               up09_id( up09_expressions, expr ), frame, up12_owner( use ),
               up09_id( up09_functions, owner ), up09_id( up12_frames, owner ),
               up09_id( up09_locals, original ), up09_id( up12_instances, original ),
               up09_id( up11_statics, original ), up09_id( up12_detached, descriptor ),
               up09_id( up12_frames, holder ),
               original_slot, slot, scope, inserted, use->iEarlyEvalPass,
               HB_COMP_PARAM->iErrorCount - errors_before, operation );
}

static void up12_disposition( PHB_HFUNC frame, const char * site, unsigned int parameters, unsigned int captures )
{
   unsigned long id = up09_id( up12_frames, frame );
   if( id )
      fprintf( up12_stream(), "disposition\t%lu\t%s\t%d\t%u\t%u\n",
               id, site, frame->iEarlyEvalPass, parameters, captures );
}
