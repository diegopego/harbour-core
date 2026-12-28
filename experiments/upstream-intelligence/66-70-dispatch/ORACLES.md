# Controles definidos antes dos ensaios

Linux x86-64 GCC gc0, uma VM ST por sessão. Casos reais só compilados.
* 66. De onde vem HBGetList_ReadModal? Experimento 08 prevê classe 71, regra 128, declaração 78/80, disparo 146/148, mesma função estática. Homônimos não unem IDs. Separar via AddMethod com referência externa se METHOD gerar STATIC.
* 67. Quem executa Result? Middle herda Parent, Child sobrescreve e chama Parent via Super. Outro ramo não substitui a escolha. Duas ocorrências em linha única e uma repetida precisam de IDs distintos de execução.
* 68. Que corpo recebe o contador? Mesmo bloco escapado e armazenado deve acumular, segunda instância começa separada. Candidata não usada permanece. Preservar 105 e truncamento. Seletor ausente sem corpo.
* 69. Quem está disponível após descarga? Consultar antes, após cada carga, descarga e recarga. Primeiro provedor em DEFAULT, segundo em OVERLOAD. Não pressupor restauração. Arquivo ausente não instala função. Rejeitar troca de sessão e thread.
* 70. Mudando só o incremento herdado, resultado deve mudar, seletor e chamador permanecem. Recusar índice obsoleto, comparar limpo e histórico e perfil reservado. Nenhuma observação elimina alternativas.
