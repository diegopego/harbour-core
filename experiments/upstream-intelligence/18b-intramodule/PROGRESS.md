# Progresso

- Base ad5a6b1f73f665f22fbc84b610e511ea2aacfe98 conferida. Branch 18B criado no checkout atual. Inventário inicial sem mudanças versionadas ou staging. Nenhum AGENTS.md aplicável encontrado.
- Auditoria dos Upstreams 11–13 e 16–18 identificou pontos de observação e as lacunas no índice vivo. Especificação principal atualizada e espelhada.
- A etapa seguinte foi consolidar o build e adicionar evidência nativa em um único observador.

- Runtime consolidado e regressão integrada do 17/18 passou após acrescentar STATIC, codeblocks, operadores, seleção de símbolos e trilha do PP. As antigas abstenções de incremento, capturas e parâmetros de bloco agora têm gabaritos positivos. A expansão do CH continua sem posição semântica única.
- Acrescentada verificação da relação entre abertura lexical e quadro nativo, além do slot emitido da tabela de captura. A etapa seguinte foi executar o gabarito novo e o caso real reservado com o observador consolidado.
- Menuto reservado passou na primeira coleta. HitTest em 212:32 aponta
  à função STATIC em 301:17 e preserva __MenuTo como origem.
- Rodadas integradas anteriores confirmaram paridade e projeção
  repetível. A suíte final inclui o caso de inicializador cuja redução
  funde leitura e destino, proprietário incompleto de bloco estendido
  e corrupção de captura, invocação e origem.
- As duas rodadas finais passaram com 18 receitas de paridade cada.
  Inventário, staging e projeção lógica coincidiram. SQLite passou
  nas verificações de integridade e chaves estrangeiras. Os gabaritos
  positivos não registraram falso vínculo ou ausência prevista.
- Evidências, hash determinístico e exemplos foram registrados em
  results/. A etapa de entrega revisa o diff, consolida o relatório
  e confirma a referência do fork.
