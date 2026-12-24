# Evidências da base oficial

- [Build e execução](native.txt) registra a reprodução, o hbtest,
  diagnósticos, as diferenças de perfil, a execução HRB e as duas pilhas SEEK.
  Os endereços dos processos foram normalizados.
- [Navegação](navigation.json) registra a reprodução de rg e LSP. Inclui
  quantidades, tempos, candidatos e controles. Os destinos compactos usam
  arquivo, linha e coluna a partir de 1. Os objetos LSP preservados têm
  coordenadas a partir de 0. A lista de funções chamadoras deriva de
  `incomingCalls`.
- [Clang AST](clang-facts.json) inclui inicializadores do campo `seek`,
  símbolos gerados por `HB_FUNC` e controles de pré-processamento C.
- [Serena](serena.json) contém as medições do primeiro teste HTTP concluído,
  com identidade dos símbolos e uma amostra das referências no perfil ST.
  A reprodução reencontrou as 143 posições de referência e os mesmos
  nomes produzidos por `HB_FUNC`. As coordenadas internas de Serena
  começam em 0.

Os comandos e versões estão no [README](../README.md).
