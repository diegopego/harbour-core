set pagination off
set confirm off
set disable-randomization off
break classes.c:3081
commands
silent
printf "installed %s %s %s\n",pClass->szName,pNewMeth->pMessage->pSymbol->szName,pNewMeth->pFuncSym->szName
continue
end
break HB_FUN_OCHRE
commands
silent
echo entered-Ochre\n
continue
end
run
