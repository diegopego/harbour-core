# Hipóteses e critérios de avaliação

Base oficial: `4b1fbdf964b8520ccd3a03d710512e50df682f53`.
A tabela registra as previsões antes das sondas. Para cada destino, comparar
arquivo, nome, escopo e posição quando a ferramenta fornecer esses dados.

| Caso | Previsão | Controle e critério de refutação |
| --- | --- | --- |
| 1. Cópia de itens | O índice C encontra a implementação e o perfil MT acrescenta chamadores | Um nome em comentário não é referência. Inspecionar as receitas e repetir as consultas antes de aceitar ausência |
| 2. SEEK | PPO expõe dbSeek. Clang identifica a ligação direta na tabela RDD | Um slot nulo não pode ser atribuído ao mesmo driver por coincidência de nome. Confirmar o caminho pela VM com DBF |
| 3. HB_FUNC | A expansão C materializa HB_FUN_DBSEEK | HB_FUN_DBSKIP é outra entidade. Consultar definição e referências para ambas |
| 4. Homônimos | Os perfis escolhem o escopo pela compilação do módulo | O executável deve distinguir retorno público de estático. Uma lista dos dois destinos não resolve o vínculo |
| 5. IIF constante | A chamada está escrita, aparece no PPO e pode desaparecer do C emitido | IIF com condição variável deve preservar a chamada. Símbolo emitido no controle ou no corpo de outra função não prova emissão no ramo constante |
| 6. PP | Uma ocorrência editável produz duas chamadas no PPO | Comparar a chamada sem PP. Linhas e repetições não são prova de intervalos de origem |
| 7. Nome em runtime | O nome fornecido escolhe a função durante a execução | Testar nomes antigo e novo antes e depois da troca só na declaração |
| 8. Casos novos | A escolher depois da triagem | Fixar previsão e controle antes dessas sondas |

Linha de base com Git, rg e leitura. Usar GCC de fato no build e Clang para
consultar a semântica do C. Usar PPO/PPT, C/HRB e execução como observações do
Harbour. Medir implantação e consultas separadamente. Para LSP, guardar
respostas breves, bytes brutos e repetir consultas até estabilidade. Uma sessão
única tem viés de aprendizagem e não permite atribuir economia causal.

O caso C adicional consulta `hb_fsCloseNonStdHandles`, exportado pela revisão
`f363d963a7`. Deve resolver usos em filesys.c e hbproces.c no Linux. Um trecho
exclusivo de outro ramo de plataforma serve de controle. Conferir no C
pré-processado pela receita real.

O caso Harbour adicional imprime `hb_mtvm()` a partir da mesma fonte ligada
com e sem `hbmk2 -mt`. A chamada emitida deve conservar o símbolo e a saída
deve mudar de .F. para .T. A saída idêntica refutaria a diferença de perfil.
