# Previsões e gabarito manual

Anotação anterior à coleta. A avaliação usa as posições apenas depois de coletar toda a unidade. Ela não alimenta a descoberta dos vínculos.

| Unidade e uso | Natureza prevista | Entrada C e origem previstas |
| --- | --- | --- |
| alert.prg 57:21, 130:21 | Duas chamadas em Alert e hb_Alert | HB_FUN_HB_COLORINDEX, src/rtl/colorind.c:49 |
| alert.prg 80:11, 153:11 | Duas chamadas em Alert e hb_Alert | HB_FUN_HB_GTALERT, src/rtl/gtfunc.c:114 |
| bridge.prg 2:21 | Referência | HB_FUN_BRIDGEPROBE, a:8 ou b:3 |
| bridge.prg 4:21, 5:21 | Duas chamadas | Mesma entrada, objeto e relocação da referência |
| local.prg 2:11 | Chamada com declaração Harbour local | STATIC na linha 4 e símbolo ELF local, sem seleção externa |

A precedência dos archives deve selecionar respectivamente a e b. Saídas previstas `151/151/S/909` e `252/252/S/909`. A ausência dos dois archives deve conservar o objeto e falhar com referência indefinida ou revelar resolução adiada. A prova de um provedor exige referência ELF, rastreio e mapa concordantes, definição no executável e identidade do insumo; qualquer desacordo impede atribuição. A função interna `hb_gtAlert` deve aparecer como chamada C na linha 116, com identidade ELF distinta do wrapper e fluxo posterior via GT. O auxiliar `sentinel` também deve ter identidade própria mesmo que a otimização elimine seu símbolo.

As regressões devem preservar Skipped em dbedit 97:36 → 367:17, a distinção de Target e @Target no 13 e um envio nativo do 14 separado das chamadas. A unidade inválida deve conservar o diagnóstico. Consultas de perfil, revisão, integridade, mapa ausente e troca de identidade exercitam abstenções separadamente. Diferenças nos canais públicos sob opções iguais refutam a paridade. Divergência física, de slot, de ligação ou de configuração refuta o elo correspondente; os elos anteriores continuam consultáveis.

O controle `deferred.prg` declara `BridgeAbsent` como DYNAMIC e toma a referência na linha 4. A previsão é uma entrada na tabela sem ponteiro C, acompanhada de abstenção sobre o provedor. Uma compilação rejeitada também fica registrada. O driver vazio pode ser ligado a essa unidade para verificar retenção, sem avaliar a referência.
