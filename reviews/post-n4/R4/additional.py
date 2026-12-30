from check import *
extra={
'chr':'FUNCTION F( @ )\nRETURN Chr( 65 ) + @',
'var':'FUNCTION F( @ )\nRETURN Chr( @ )',
'ppok':'#define TargetLong Other\nFUNCTION F( @ )\nRETURN @',
'iter':'FUNCTION F( a )\nLOCAL @\nFOR EACH @ IN a\n   OutStd( @ )\nNEXT\nRETURN a',
'short':'FUNCTION F( Longer )\nRETURN Longer',
}
for v in sys.argv[1:]:
    for k,s in extra.items():
        s+='\n'
        test(v,k,s.replace('@','x').encode(),s.replace('@','TargetLong').replace('Longer','q').encode(),False,to='q' if k=='short' else 'TargetLong')

for v in sys.argv[1:]:
    for k,define in [('activate','TargetLong'),('control','Something')]:
        s='FUNCTION F( @ )\n#define '+define+' 88\nRETURN @ + @\n'
        test(v,k,s.replace('@','x').encode(),s.replace('@','TargetLong').encode(),False)

for v in sys.argv[1:]:
    def expr(k,l,c):
        hist=k=='alert'
        cmd=[D/('i'+v)/'bin/hbci','--project',Path.cwd() if hist else D/'units'/k,'--state-dir',D/(('hist' if hist else 'state')+v),'--profile',k if hist else 'r4','expression-origin','--at',('src/rtl/' if hist else '')+k+'.prg',str(l),str(c)]
        a=json.loads(sp.check_output(cmd))
        for x in a['rows']:
            print(v,k,l,c,x['owner'],x['expanded'],x['decision'],x['first_missing'],[(r['phase'],r['literal']) for r in x['steps']])
    for k,s in [('enum','FUNCTION F( a )\nLOCAL @\nFOR EACH @ IN a\nNEXT\nRETURN a\n'),('enumfirst','FUNCTION F( a )\nLOCAL @\nFOR EACH @ IN a\n   IF @:__enumIsFirst()\n      RETURN @\n   ENDIF\nNEXT\nRETURN a\n'),('flip','FUNCTION F( @, y )\nRETURN y - @\n')]:
        test(v,k,s.replace('@','x').encode(),s.replace('@','TargetLong').encode(),False)
    for k in ['pair','flip','enum']:
        for c in ([13,16] if k!='enum' else [7]):
            cmd=[D/('i'+v)/'bin/hbci','--project',D/'units'/k,'--state-dir',D/('state'+v),'--profile','r4','references','--at',k+'.prg','2' if k=='enum' else '1',str(c)]
            a=json.loads(sp.check_output(cmd))
            print(v,k,c,[(x['site'][1:],x['access']) for x in a['rows']])
    if v in ('c8f9aa4d','b7776511'):
        for k,l,c in [('chr',2,8),('var',2,8),('dead',2,18),('dead',2,29),('ghost',2,21),('alert',51,40),('alert',113,27),('alert',113,35),('alert',113,56),('alert',116,43)]:expr(k,l,c)
