# Direção arquitetural do HBCI

Diego, proprietário do projeto, propõe analisabilidade gradual e opcional
para Harbour, com tipos explícitos, contratos e fronteiras confiáveis.

- Preservar retrocompatibilidade integral com extensões desabilitadas e
  ativá-las opcionalmente por flags.
- Permitir declarações explícitas de tipos e verificação explícita de
  compatibilidade. Inferir automaticamente declarações de tipos fica fora
  dos objetivos do projeto.
- Investigar fluxo interprocedural de valores e contratos explícitos de
  efeitos e fronteiras confiáveis. Rastrear a origem e a validade de cada
  premissa.
- Distinguir prova estática, observação de execução, premissa declarada
  pelo programador e capacidade sem suporte.
- Tratar compilador, pré-processador, macrocompilador e VM oficiais como
  fontes autorizadas sobre a linguagem. Ferramentas auxiliares podem
  transportar, validar, armazenar e consultar evidências.
- Manter gramática e semântica no Harbour oficial. Usar busca textual
  para descoberta e inspeção, com prova semântica proveniente de evidência
  autorizada.

O ciclo 5 trata de distribuição, desempenho e adoção. Sintaxe, sistemas de
tipos, contratos e flags de linguagem ficam para ciclos futuros.
