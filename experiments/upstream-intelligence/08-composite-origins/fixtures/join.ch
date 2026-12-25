#xtranslate JOIN( <a>, <b> ) => <a><b>
#xtranslate SEP( <a>, <b> ) => <a>_<b>
#xtranslate TWICE( <a> ) => <a><a>
#xtranslate DECL( <name> ) => FUNCTION <name>()
#xtranslate BUILD( <a>, <b> ) => DECL( <a><b> )
