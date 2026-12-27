# Execução do Ciclo 8

- Checkout limpo na base aprovada `8070bb342c7297df4cbe6066db7aef5ca5672f0d`.
  A consulta ao fork confirmou a mesma base. Nenhum AGENTS.md foi encontrado
  no checkout ou nos diretórios superiores. Sem subagentes.
- A montagem inicial de .git era somente leitura. A criação do branch e
  o primeiro commit passaram pela revisão automática do sandbox.
- Os modos calls, core e runtime passaram antes da troca da raiz.
  A primeira passagem historical encontrou o observador em edição e falhou
  ao compilar por uma chamada inserida no encerramento do escopo errado.
  A correção mantém a coleta no encerramento do P-code final. A
  verificação histórica e o controle de bytes adulterados passaram após a troca.
- A validação inicial mostrou que uma chamada imediatamente retornada
  pode virar DO. A correção separou o resultado em pilha do registrador de
  retorno e testou retorno direto nos controles de ligação e recursão.
- O gabarito inicial esperava `generation_missing` para a folha antiga.
  Como outro perfil ainda referencia a geração, a consulta corretamente
  devolveu `profile_mismatch`. O teste passou a exigir esse estado
  nessa configuração e manteve a verificação do snapshot histórico.
- A regressão histórica avançou pelas suítes de runtime, cumulativa,
  produtos, semântica, PP e contrib. A asserção do teste de
  compatibilidade ainda fixava a versão 0.7.0 e ABI 8 como candidato.
  Foi atualizada para 0.8.0 e ABI 9, preservando as verificações de
  leitura anterior, rejeição e reversão. A bateria foi reiniciada.
- A repetição cumulativa com a asserção corrigida terminou com sucesso.
  Os resultados compactos registram os denominadores, as amostras de
  produto e os motivos de recusa. A transição ABI 8 → 9 confirmou
  duas relações históricas intactas e três unidades coletadas no update.
