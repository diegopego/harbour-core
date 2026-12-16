# Projetos reais para testar a AST de Harbour

Seleção por manifesto de build com pelo menos três fontes PRG ativos, classes
e funções. A ordem prioriza colisões de nomes, herança e usos em aplicações.
A amostra serve para regressão. Não estima a frequência de recursos na base
de usuários do Harbour.

| Manifesto | PRG | Classes | Com origem / registros | PRG aceitos por `-kn` | Caso principal |
|---|---:|---:|---:|---:|---|
| [hbhttpd](../../contrib/hbhttpd/hbhttpd.hbp) | 3 | 14 | 26/26 | 1 | Servidor em biblioteca, dois métodos Output independentes |
| [hbdoc](../../contrib/hbdoc/hbdoc.hbp) | 5 | 6 | 55/55 | 4 | Geradores de documentação, sobrescrita e super |
| [hbxlsxml](../../extras/hbxlsxml/hbxlsxml.hbp) | 3 | 3 | 61/61 | 2 | Planilha, estilos e funções de escape |
| [uhttpd](../../extras/httpsrv/uhttpd.hbp) | 4 | 2 | 44/44 | 0 | Servidor executável, sessão e cookies |
| [modules](../../extras/httpsrv/modules.hbp) | 5 | 2 | 11/11 | 4 | Módulos HRB, TableManager e BasicXML no mesmo arquivo |
| [hbtip](../../contrib/hbtip/hbtip.hbp) | 18 | 18 | 248/252 | 12 | Clientes de protocolos, propriedades e operadores HTML |
| [xhb](../../contrib/xhb/xhb.hbp) | 42 | 41 | 571/610 | 24 | HB_LogChannel e subclasses, sobrecarga de operadores |
| [hbxpp](../../contrib/hbxpp/hbxpp.hbp) | 16 | 7 | 21/23 | 15 | TBrowse, tipos escalares e operadores |
| [hbmisc](../../contrib/hbmisc/hbmisc.hbp) | 12 | 2 | 15/15 | 8 | TFileRead e Twirler em biblioteca de funções |
| Total | 108 | 95 | 1052/1097 | 70 | |

## O que testar primeiro

1. Em [core.prg](../../contrib/hbhttpd/core.prg), acompanhar a declaração
   MODULE FRIENDLY de UHttpd, METHOD Run na linha 37 e a implementação na
   linha 68. [hbclass.ch](../../include/hbclass.ch) usa __HB_CLS_ASSTRING
   com o marcador `<(FuncName)>`. No registro `oClass:AddMethod( "Run", @UHttpd_Run(), ... )`
   a string volta aos três bytes de Run na linha 37. O identificador composto
   UHttpd_Run exige associação semântica. Ele não tem um intervalo único para
   edição. [eshop.prg](../../contrib/hbhttpd/tests/eshop.prg) chama oServer:Run
   na linha 103 e serve de consumidor separado, fora dos três PRG da biblioteca.
2. Em [widgets.prg](../../contrib/hbhttpd/widgets.prg) o teste exige duas
   origens diferentes para Output. A prova seguinte será renomear UWBrowse:Output
   preservando UWOption:Output e conferir os receptores. Não editar hbclass.ch
   para trocar um nome de aplicação.
3. Em [hbdoc](../../contrib/hbdoc/_txt.prg) seguir GenerateAscii, GenerateText
   e TPLGenerate em dois arquivos. Conferir NewDocument e NewIndex nas
   declarações, implementações e chamadas via ::super antes de editar.
4. Os 45 registros sem origem simples incluem 43 operadores e dois nomes
   derivados de ASSIGN em [thtml.prg](../../contrib/hbtip/thtml.prg).
   Por exemplo, ASSIGN TEXT gera _TEXT. O teste exige que esses nomes
   derivados e os operadores + e - não ganhem uma posição de edição direta.

## Política dinâmica

O inventário é feito em modo normal. O teste também compila cada módulo com
bloqueio e com aviso (`-kn1 -es0`). Exige que os mesmos módulos recebam
W0035 e E0079 em suas respectivas compilações, e que os bytes do HRB em
modo de aviso sejam idênticos aos da compilação normal. Os projetos servem
apenas de amostra para testes. Nenhuma migração é aplicada a eles. Houve 38 módulos com E0079, dos quais três
apenas com macrotext. Em [xlsxml.prg](../../extras/hbxlsxml/xlsxml.prg)
as tabelas com entidades como `&amp;` produzem E0079 nas linhas 382 e 404.
Compilei esse módulo isoladamente com `-kn -km` e os dois erros desapareceram.
A opção -km desliga substituição macrotext e pode alterar o comportamento
do código legado. Não foi aplicada à amostra. Avaliar essa dependência antes
de recomendar a extração de uma camada dinâmica. Passar em -kn tampouco
prova a identidade do receptor de uma mensagem.

## Reprodução

Na raiz, após compilar a branch em Linux/GCC com hbmk2 e as dependências
dos projetos disponíveis, execute

```sh
sh tests/ast/real_projects.sh > projects.json
```

O teste usa o plano de hbmk2 -traceonly -rebuild e reaproveita opções de
pré-processamento e compilação. Compila cada PRG isolado com -m, compara
o HRB normal byte a byte com o instrumentado e lê a AST parcial. Não faz
link nem executa servidores. Os números podem variar com a configuração.

Classes contam marcadores _HB_CLASS no PPO. A lista functions é uma estimativa
por declarações FUNCTION no PPO, excluindo o padrão LOCAL Self AS CLASS.
Registros contam chamadas AddMethod e AddInline com primeiro argumento
string na AST, incluindo operadores. Não abrangem todas as formas de membro.
Todos os seletores contados nesta execução vieram de hbclass.ch. O campo
origin guarda o intervalo de bytes [start, end) do identificador convertido
em string. Uma origem conhecida não autoriza automaticamente uma substituição.
