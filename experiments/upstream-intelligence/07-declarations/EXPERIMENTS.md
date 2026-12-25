# Previsões e gabarito antes da coleta

O gabarito foi obtido por inspeção dos arquivos, independentemente do
coletor. As linhas e colunas começam em 1. A avaliação confrontará os
bytes dessas posições e a chave física completa com os eventos nativos.

| Perfil | Nome recebido → símbolo esperado | Tipo e escopo | Ocorrência esperada |
| --- | --- | --- | --- |
| direto | BEFORE | PROCEDURE pública sem parâmetros | direct.prg:1:11, Before |
| direto | MIXED | FUNCTION pública com parâmetro | direct.prg:5:10, MiXeD |
| direto | AFTER | PROCEDURE estática com parâmetro | direct.prg:11:18, After |
| direto | STEP | FUNCTION estática sem parâmetros | direct.prg:15:17, sTeP |
| direto | STARTUP → STARTUP$ | PROCEDURE INIT sem parâmetros | direct.prg:18:16, StartUp |
| traduzido | ARGNAME | FUNCTION pública | translated.prg:3:6, ArgName, cópia de argumento |
| traduzido | LITNAME | PROCEDURE pública | names.ch:2:39, LitName, literal de regra |
| duplicado | REPEATNAME duas vezes | FUNCTION aceita, PROCEDURE rejeitada | duplicate.prg:1:10 e 4:11, RepeatName |
| opção | FROMOPTION | FUNCTION pública | PP identificado, raiz sem intervalo de arquivo |
| implícito | IMPLICIT | PROCEDURE pública, quadro de arquivo | sem IdentName |
| alert original | ALERT, HB_ALERT | FUNCTION públicas | nomes nas duas linhas FUNCTION do PRG |
| alert com -dHB_CLP_UNDOC | anteriores e __NONOALERT | PROCEDURE pública adicional | nome na linha PROCEDURE do PRG |

Em direct.prg, 2:4, 7:14 e 12:4 são chamadas de MIXED. A avaliação
trocará deliberadamente o vínculo de declaração pelo vínculo de uma
chamada. A sequência/intervalo incorreto precisa ser rejeitado mesmo
com nome normalizado igual. STEP exercita uma alternativa de IdentName.
A ação precede a análise dos parâmetros e pode executar com lookahead
já carregado. Nenhuma contagem do lexer no instante da ação serve para
estabelecer qual terminal ela consome.

No controle de edição, ArgName vira NewName exclusivamente no PRG.
LitName vira AltName exclusivamente no CH. A posição permanece a mesma.
Em cada caso a outra declaração e todos os demais retornos do PP
devem conservar sequência, tipo e valor. O C oficial precisa mudar e
mostrar o novo símbolo. A duplicação deve retornar erro, com registros
nativos preservados como observações de uma unidade inválida.

Para alert, serão usados o perfil original de 06 e o mesmo perfil com
-dHB_CLP_UNDOC. Os cinco includes diretos e os transitivos do PRG
serão verificados. hbsetup.ch define HB_CLP_UNDOC, mas não aparece na
cadeia de includes esperada. A ausência do ramo é hipótese a testar
com PPO, C e os registros, não uma propriedade presumida de omitir -d.
Com o ramo ativo, espera-se também um auxiliar de inicialização de
estáticas. Para tgetlist, exigimos paridade com o perfil original do 06
e classificaremos apenas a origem que o PP sustentar.

A/B/C precisam coincidir em status e presença e bytes de stdout, stderr,
PPO, PPT e C. Igualdade de ausências preserva a paridade do controle
inválido, sem torná-lo consultável. B/C também precisam coincidir em
todos os retornos e demais eventos de 06. Se houver regeneração,
primeiro confrontaremos tabelas e comportamento do parser regenerado
sem observação com A. Resultados físicos exigem o elo via IdentName,
cadeia validada do PP e igualdade de bytes. Lacunas não contam como
erros de exatidão em unidade sem gabarito independente.

Antes da rodada com undef, a primeira observação confirmou o ramo
ativo com e sem -d. A tabela gerada do build contém HB_CLP_UNDOC,
herdado de hbsetup.ch por hbstdgen.ch. O novo contraste previsto usa
-undef:HB_CLP_UNDOC, que o driver aplica depois de carregar as regras
embutidas. Esperamos apenas ALERT e HB_ALERT nesse perfil e ausência
da variável estática e do auxiliar correspondente. O perfil -d será
mantido como controle de configuração redundante.
