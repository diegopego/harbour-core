# Especificação

Determinar a menor combinação de ferramentas que permite ao Codex investigar,
alterar e validar o Harbour oficial com evidências reproduzíveis. Comparar
busca e leitura, o compilador oficial, clangd, Clang AST, Serena e pelo menos
um candidato de navegação Harbour viável. Usar Linux/GCC e separar a VM
simples da MT. Tratar custo por tarefa e precisão como medidas distintas.

1. Partir do SHA oficial de [BASE.md](BASE.md). Exportar apenas essa revisão.
   Executar em ambiente isolado, com ferramentas públicas e sem dependência
   da linha AST experimental. Toda alteração versionada fica nesta pasta.
2. Fixar previsões e controles em [EXPERIMENTS.md](EXPERIMENTS.md). Medir o
   build oficial e executar hbtest. Exercitar PPO, PPT, dependências,
   diagnósticos, C gerado, HRB e o executável final.
3. Capturar receitas reais do GCC para clangd. Confirmar estabilidade do
   índice. Consultar definição, referências e hierarquia quando disponível.
   Usar AST do Clang para slots de RDDFUNCS e separar inicialização,
   herança e despacho observado.
4. Testar `hb_itemCopy`, a cadeia SEEK, as identidades `HB_FUN_*`,
   homônimos com CH, remoção de ramo constante, duplicação pelo pré-processador,
   despacho por nome em runtime e dois casos inéditos.
5. Comparar resultados com posições, símbolos, escopo e execução nos
   perfis pertinentes. Registrar falsos positivos e o ponto em que falta
   informação. Medir preparo e consultas, tamanho bruto e resumo apresentado.
   Identificar o que exige interpretação.
6. Reproduzir com um novo export e apenas os arquivos deste spike.
   Publicar relatório, evidências compactas e scripts reprodutíveis no fork.

Usar o pré-processador, o parser e os vínculos do compilador como fonte
para fatos do Harbour. Os scripts próprios transportam mensagens, consultam
fatos estruturados e orquestram testes. O único parser Harbour independente
executado pertence à extensão avaliada e seus resultados são comparados
com os artefatos oficiais.
