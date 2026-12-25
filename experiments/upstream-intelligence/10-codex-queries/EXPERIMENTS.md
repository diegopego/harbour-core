# Protocolo e gabarito do Upstream 10

Fixado antes da implementação e das medições. O gabarito abaixo combina leitura
direta dos fontes e verificações publicadas de 08/09. O avaliador compara as
respostas da CLI com estes pontos, sem usar seus adaptadores ou IDs para
determinar a resposta esperada.

## Vínculos em alert.prg, perfil original

Coordenadas de linha:coluna em bytes, base 1. W significa escrita, R leitura,
e ? acesso indeterminado nos dados publicados. A declaração e a lista de usos
são unidades de avaliação separadas.

| Declaração | Proprietária e categoria | Usos observados esperados |
| --- | --- | --- |
| cMessage 28:17 | ALERT, PARAMETER | 47:22 R, 51:4 W, 51:25 R, 80:23 R |
| cMessage 87:10 | HB_ALERT, LOCAL | 111:7 W, 113:10 ?, 116:7 W, 118:7 W, 123:7 W, 153:23 R |
| cColorHigh 30:10 | ALERT, LOCAL | 55:7 W, 58:7 W, 80:57 R |
| cColorHigh 88:10 | HB_ALERT, LOCAL | 128:7 W, 131:7 W, 153:57 R |

Consulte separadamente 51:4 e 51:25 e confirme a declaração e o papel em
cada uso. Em 113:27, cString deve apontar para 90:10 com acesso ?. Em
113:79, o segundo cString deve apontar para a mesma declaração com R.
Para s_lNoAlert em 37:7 a resposta deve preservar R e abster-se de ligar
ao STATIC de 25:8. A lacuna na lista da unidade tem escopo diferente da
lacuna de vínculo ou de acesso no ponto específico.

### Caso reservado, anotação manual

Escolhido por inspeção de alert.prg antes da implementação. A consulta
parte de **nPos em 60:70**. A declaração esperada é 33:10, um LOCAL
de ALERT. A lista esperada pela leitura manual é 59:17 W, 60:33 R e
60:70 R. Os nPos de hb_Alert (91, 132 e 133) ficam de fora. Se o traço
publicado se abstiver em algum desses pontos, registre a diferença.
Esta escolha pelo mesmo agente não configura teste cego.

## Registro de funções em tgetlist.prg

Para HBGETLIST_READMODAL, confira nesta ordem HBGetList no PRG
linha 71 [2652,2661), o sublinhado no CH linha 128 [5563,5564) e
ReadModal no PRG [2754,2763) linha 78 no original ou [2836,2845)
linha 80 em sem-c53. A FUNCTION registrada é distinta da implementação
METHOD selecionada nas linhas 146 ou 148, respectivamente. O ponto
da implementação não conta como fragmento do nome. A inversa do CH
128:74 deve produzir 31 ou 23 declarações, uma contribuição por
declaração, no perfil correspondente. Confira os conjuntos contra a
auditoria publicada de 08 (tgetlist.tsv, registros com esse intervalo
do CH), por nome e por perfil. Compare também a inversa do terceiro
fragmento no PRG. Os registros de 09 para a unidade não incluem
evidência de variáveis.

## Controles de confiabilidade

Arquivo válido mas ausente, perfil inexistente, posição sem registro,
unidade rejeitada, PRG alterado, include alterado com PRG intacto,
include indisponível e observações com registro removido devem produzir
status estruturado, motivo e saída 2. Não publicar vínculos positivos
sobre bytes divergentes. Verificar seleção de CH compartilhado,
separação de perfis, duas expansões sobre a mesma origem em double.prg,
uso fundido de slots.prg e preservação de partes de origem sem raiz.
O teste histórico deve exigir bytes coincidentes para converter
linha/coluna e sinalizar quando só dispõe dos offsets publicados.

## Comparação A/B

O reprodutor registra os comandos, parâmetros, versões e seleções.
A usa rg em modo sem configuração do usuário. B usa hbq em texto.
As perguntas são as mesmas e ambas as abordagens recebem arquivo,
perfil, nome ou ponto conforme a tarefa. Para os usos de cMessage e
nPos, A pode recortar lexicamente a função solicitada e excluir a
posição da declaração. Para o nome composto, A pode procurar
HBGetList, ReadModal e o separador na regra em ambos os arquivos.
Para o CH compartilhado, A pode procurar os METHOD candidatos e a
regra. A mesma busca pode dar candidatos para ambos os perfis.
Inclua uma pergunta exclusivamente textual sobre a grafia da regra.

O avaliador conta candidatos (linhas ou ocorrências emitidas pelo rg,
registros ou fragmentos selecionados pela CLI, discriminando a unidade)
e itens pertinentes (a posição exata ou o fragmento contendo o alvo).
Contexto e candidatos de outra função ou perfil são itens para
inspecionar. Só uma afirmação positiva errada conta como falso
vínculo. A falta de um candidato pertinente e a falta de prova
estruturada são contadas separadamente. Uma abstenção explícita é
correta quando falta evidência no recorte. Silêncio é tratado como
falta de resposta quando se esperava uma abstenção. Na tarefa
puramente textual, uma correspondência de bytes é prova suficiente.

Compare stdout em bytes (formato humano compacto, com diferenças de
metadados registradas) e a mediana de sete processos por comando,
com aquecimento fora da medição. As medidas incluem inicialização
e leitura. Não medir custo de compilação/construção, tokens, créditos
ou produtividade humana/do modelo. Sem comparações entre agentes.
Escopo fora do gabarito inclui vínculos arbitrários no Core, expansão
de chamadas, ligação geral de métodos, STATIC, e efeito em execução.
