# Gabaritos

Coordenadas base 1 em bytes, determinadas nos fontes antes da coleta
de cada caso novo. Repita o gabarito da fixture em gc0 e gc3. A
coluna de declaração identifica o alvo cuja identidade deve reaparecer
em todas as ocorrências da mesma linha da tabela.

| Declaração em unit.prg | Categoria | Usos previstos |
| --- | --- | --- |
| 3:8 | MODULE_STATIC | 31:11 R |
| 3:27 | MODULE_STATIC com inicialização por dimensão | 31:40 R |
| 6:11 | FUNCTION_STATIC com inicialização explícita | 21:11 R |
| 7:10 | LOCAL com inicialização explícita | 8:4 RW, 8:21 R, 9:4 W, 9:13 R, 10:6 RW, 11:4 RW, 13:36 R, 15:19 A, 16:19 A, 18:15 R |
| 12:17 | BLOCK_PARAMETER, homônimo da LOCAL | 12:33 R |
| 13:21 | BLOCK_PARAMETER, dois níveis de bloco | 13:44 R |
| 17:19 | BLOCK_PARAMETER de bloco estendido | 18:7 RW, 19:22 R |
| 26:26 | PARAMETER em PROCEDURE | 27:4 W, 27:13 R |

O uso 13:36 deve ter proprietário em 13:18, cujo quadro lexical
pai começa em 13:14 e contém o descritor destacado da LOCAL 7:10.
O uso 18:15 tem descritor no bloco 17:16 para a mesma declaração.
A captura tem slot negativo e evidência da posição local positiva
na tabela emitida. A inversa da LOCAL exclui o homônimo de 12:17.

| Posição | Operação e destino |
| --- | --- |
| 8:13, 12:25, 13:28, 19:14 | Quatro chamadas de HELPER, função STATIC em 23:17, cada qual no proprietário lexical correspondente |
| 14:11 | Referência por função a HELPER, separada das chamadas |
| 15:7 | DO direto para WORKER, PROCEDURE STATIC em 26:18 |
| 16:4 | Símbolo EXTERNALSINK sem alvo comprovado |
| 21:26 | Chamada direta a MODULEREADER declarado em 30:10 |
| 21:43, 33:17 | Abstenção de posição no gatilho JOIN. Concatenação nativa de dois argumentos e literal de CH. Destino semântico do símbolo LOCAL_CALLEE preservado em proveniência. |
| 31:26 | Abstenção na posição de MODULE_READ. A trilha deve mostrar definição, origem literal no CH e vínculo nativo com 3:8. |

Controle inválido `invalid-capture.prg` deve rejeitar acesso ao
parâmetro de bloco externo com E0005. Confira paridade do erro.

Os gabaritos reais usam `-I include`.

- `dirscan.prg` 76:11 e 64:20 apontam para função STATIC
  HB_DOSCAN em 51:17. A primeira chamada saiu de HB_DIRSCAN e a
  segunda saiu da própria HB_DOSCAN. 94:21 aponta para HB_DIRREMOVEALL
  em 81:10. O uso 66:22 em bloco referencia LOCAL ARESULT em 55:10
  e está no bloco 65:16.
- Reservado `menuto.prg` 212:32 aponta para HITTEST em 301:17.
  __MENUTO em 50:10 é a origem, e 217:36 é comentário sem vínculo.
  Preservar o primeiro resultado de inspeção do caso reservado.
- Os gabaritos publicados do Upstream 18 continuam sendo exercitados
  para PARAMETER, LOCAL, perfis, posições, revisões e inversa. Os casos
  de fronteira do 18 foram atualizados somente onde o 18B acrescentou
  evidência. Ver `test_local.py` e `test_live.py`.

Em `introspect.prg`, 2:25 deve ligar ao formal em 1:22. O
compilador substitui o argumento pelo slot na consulta
HB_PIsByRef. O gabarito exige vínculo comprovado, acesso U e
evidência da seleção nativa, sem presumir leitura, escrita ou
passagem literal de endereço na emissão.

Em `lexical-gap.prg` o bloco estendido começa em 2:15 enquanto
o quadro do bloco curto externo ainda não existe. O diagnóstico
de proprietário deve impedir que o uso 3:14 e a abertura
interna sejam atribuídos à rotina ou a um bloco homônimo.

Em introspect.prg, 5:19 e 6:11 também testam R para a LOCAL em
5:10. A redução de value := value + 1 deve preservar a leitura
original e a inicialização deve ficar na declaração.
