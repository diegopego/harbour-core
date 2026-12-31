set pagination off
set confirm off
set disable-randomization off
break classes.c:3081
commands
silent
printf "installed %s %s %s\n",pClass->szName,pNewMeth->pMessage->pSymbol->szName,pNewMeth->pFuncSym->szName
continue
end
break classes.c:2892
commands
silent
printf "locked %s %s\n",pClass->szName,szMessage
continue
end
break HB_FUN_DARK
commands
silent
echo entered-Dark\n
continue
end
run
