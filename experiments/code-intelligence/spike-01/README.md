# Reprodução dos artefatos

`reproduce.sh` recebe o checkout Git com a revisão fixada. Requer Bash, Git, GCC, Clang, clangd, intercept-build, GNU Make, Bison, M4, Python 3 e GNU time. As variáveis INTERCEPT_BUILD e CLANGD aceitam o nome ou caminho do executável. As sondagens e os hooks executam apenas sobre a cópia criada pelo script.

`reproduce-serena.sh` recebe o diretório experimental exibido pela primeira etapa, os executáveis Serena e Python de seu ambiente isolado e o executável clangd. Use `SPIKE_TRY_MCP=1` para incluir o cliente MCP quando o ambiente permitir o transporte. A configuração do Codex fica fora do procedimento.

Os JSON registram posições LSP e Serena a partir de zero. O relatório converte para linhas humanas a partir de um. Os logs verbosos gerados na reprodução ficam no diretório experimental. O ZIP contém apenas registros selecionados. Cada arquivo .time é uma amostra do processo e seus filhos conforme GNU time. Os tempos por operação se encontram nos JSON.

O relatório principal é [SPIKE-01-HARBOUR-CODE-INTELLIGENCE.md](SPIKE-01-HARBOUR-CODE-INTELLIGENCE.md). Alguns logs e exemplos de C gerado tiveram espaços finais e linhas vazias finais removidos para versionamento.
