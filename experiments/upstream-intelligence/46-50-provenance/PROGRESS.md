# Execução do Ciclo 6

- Checkout conferido em `dd77991884c44cfd1f090d6fbaae198c48328665`.
  PLANO-HBCI-2.md era a única entrada local nova. AGENTS.md não foi
  localizado no checkout. A tentativa de criar o branch com o sandbox
  comum retornou erro de somente leitura em .git. A criação autorizada
  prosseguiu com a permissão de escrita do Git.
- O candidato 0.5.0 passou antes da substituição de SPIKE-MAIN.md.
  O reprodutor do Ciclo 5 conservou a comparação histórica, fixada no
  blob Git de sua própria especificação.
- A primeira tentativa cumulativa parou na regressão operacional porque
  o HEAD mudou durante a preparação do perfil RTL. A repetição foi
  iniciada com os commits de implementação concluídos e HEAD estável.
- `bwrap --unshare-all` falhou ao configurar loopback. A repetição usou
  um namespace de rede externo e bwrap para separar a montagem e os PIDs.
- O primeiro gabarito de bytes ignorou o inicializador explícito do
  opcode de índice zero. Ajustado o leitor restrito da enumeração, os
  offsets do compilador corresponderam aos bytes gerados.
- A busca por nome e a busca por posição inicialmente expuseram detalhes
  de destino diferentes para uma chamada local. O percurso agora
  apresenta a mesma linha de evidência para os três seletores.
- O primeiro controle de perfil escolheu gc3 em ambos os lados, pois
  gc3 é o padrão do perfil direto. A mesma geração foi corretamente
  reutilizada. O controle com gc0 e gc3 demonstrou o diagnóstico.
- A resolução de github.com falhou no sandbox padrão. A verificação
  no fork pelo caminho de rede autorizado funcionou.
