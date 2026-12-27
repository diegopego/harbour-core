# Gabaritos fixados antes da comparação

| Carga | Entrada e perfil | Resultado independente | Controle negativo |
|---|---|---|---|
| RTL | src/rtl/alert.prg, include oficial | Alert público referencia hb_Alert | Não tratar hb_Alert como STATIC |
| Escritas | 56-60-values/fixtures/controls.prg | Overwrite usa a segunda escrita | A primeira escrita não alcança a leitura |
| Instâncias | Repeated em controls.prg | 10 e 20 pertencem a ocorrências distintas | Não compartilhar argumentos |
| Três PRGs | main.prg, middle.prg, leaf.prg do Ciclo 8 | Main chama MyFunc, que chama MyFunc1. Saída isolada 22 | Remover folha e trocar provedor |
| Aplicação independente | fixtures do novo ciclo, dois perfis | A ligação a Helper é estática. CH altera a constante de retorno | Evidência de perfil divergente é recusada |
| Core | captura Make do ciclo anterior | Alert disponível entre 112 unidades | Compilador sem análise só serve de controle |
| Reserva | diamante do teste de composição | Duas origens alcançam o join e cada ocorrência mantém identidade | Remover o provedor de um ramo |

A unidade de comparação é a resposta normalizada com mesma pergunta, identidade de ocorrência, evidência e paginação. Fronteiras distintas excluem a pergunta da comparação de desempenho. Registrar amostras individuais e mediana. Para cargas pequenas, cinco repetições. Cargas longas devem identificar o recorte efetivamente medido.
