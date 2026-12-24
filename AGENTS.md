# Harbour • refatoração de aplicações

Responda a Diego em português. Trabalhe em uma única sessão, sem subagentes, delegação ou orquestração, salvo novo pedido explícito. Builds paralelos locais são permitidos. Não crie perfis de agentes nem altere configurações do Codex.

## Modo de trabalho

- Diego seleciona Astra Leve no cliente para o trabalho cotidiano. Este arquivo orienta o comportamento e não troca o modelo. Execute a tarefa com o modelo ativo, sem exigir confirmação da seleção.
- Quando uma hipótese puder ser testada com pouco custo, faça o experimento antes de prolongar a especulação. Compare uma previsão com o resultado real. Se ela falhar, revise a hipótese. Questione decisões antigas quando houver evidência.
- Se um caso mínimo reproduzível continuar contradizendo a interpretação do compilador após consultar o código e executar um teste discriminante, explique a divergência e sugira Médio na mesma sessão. Continue as partes independentes. Não aumente o esforço automaticamente. Alto fica a critério de Diego.
- Execute as etapas autorizadas sem pedir aprovação para cada comando rotineiro. Diante de “siga”, retome a próxima ação acordada. Perguntas e pedidos de opinião não autorizam edições por si sós.
- Leia só o contexto necessário. Reutilize resultados válidos. Guarde logs extensos fora do Git e apresente apenas os trechos que sustentem a conclusão. Relate mudanças, testes, limitações e próxima ação de forma breve.

## Retomada e registro

1. Ao iniciar ou retomar após mudança de contexto, confira `git status -sb` e `git log -1 --oneline`. Preserve o trabalho local. O ponto de transferência foi `61191fa` em `experiment/consolidate`. Nunca reverta avanços para voltar a esse ponto.
2. Leia `doc/ast/STATUS.md` se existir. Compare com o estado atual e consulte somente as seções pertinentes de `doc/ast/identity.md`. O trecho “Retomar em seguida” do roteiro antigo sobre herança antecede a consolidação. Dê precedência às instruções atuais de Diego.
3. Ao concluir um marco ou interromper uma investigação com trabalho pendente, crie ou atualize `doc/ast/STATUS.md` em até 30 linhas. Registre revisão testada, perfil, resultados medidos, divergências, pendências e uma próxima ação executável. Substitua o estado anterior. Evite duplicar o diário ou transcrever a conversa.
4. Registre em `doc/ast/identity.md` apenas descobertas duráveis, com hipótese, reprodução, evidência, conclusão e limites. Continue a numeração existente. Mantenha as decisões próximas das evidências. Não crie outro diário em paralelo.

## Critérios técnicos permanentes

A meta é consultar referências e renomear símbolos no fonte físico de aplicações com vários `.prg` e `.ch`. Use projetos do core como casos de teste em cópias temporárias. Preserve o suporte a funções e a classes definidas por comandos de cabeçalhos.

- **Compilador.** Extraia a AST, as reduções e os vínculos do próprio Harbour. Prefira hooks de leitura. Não recrie léxico, gramática ou resolução em outro analisador. Documente dependências do código gerado pelo Bison e compare com o compilador de controle.
- **Pré-processador.** O PP transforma tokens sob demanda, antes do consumo pelo parser. Respeite as regras do autor. Diferencie captura, expansão, posição física e destino semântico. Use o PPT para investigar regras e o PPO para observar a saída. Um token de um CH pode produzir vários papéis ou destinos em módulos diferentes.
- **Refatoração.** Verifique também os vínculos que deveriam permanecer intactos. Compilar com sucesso não prova preservação do comportamento. Dê evidências concretas ao apontar conflitos. Declare o perfil analisado e os limites de cobertura de nomes dinâmicos, consumidores externos e ramos inativos. Não bloqueie um projeto inteiro por mera suspeita.
- **Transações.** Separe consulta, prévia e aplicação. Antes de escrever, confira a revisão, simule em cópia privada e valide as mudanças esperadas nos vínculos e HRBs. Teste falhas, recuperação, desfazimento e atualização do índice. Não prometa atomicidade simultânea de vários arquivos.
- **Escala.** Priorize casos difíceis entre módulos desde o início. Compare o índice incremental com análises completas independentes. Meça separadamente carga inicial, atualização, consulta, prévia e escrita. A meta experimental de 100 ms refere-se à atualização incremental. Registre tamanho da amostra e mediana. Use percentis de cauda apenas com amostras suficientes.
- **Escopo.** Consolide estrutura nativa, índice incremental e refatoração transacional antes de investir em linguagem nova. Preserve para depois contratos explícitos, hashes sem inferência por semelhança, imutabilidade, registros, uniões, MATCH, linter e políticas opcionais para código dinâmico. A direção para Eval, macros, PUBLIC e PRIVATE é migração voluntária com níveis desligado, aviso e erro e exceções por arquivo. Não apresente propostas como garantias implementadas.

## Primeira retomada sem STATUS.md

Verifique primeiro o que já foi executado localmente. Para lacunas, reproduza a linha de base em Linux/GCC. Os comandos abaixo pressupõem uma árvore limpa de produtos de compilação. Se necessário, use uma cópia isolada da revisão correta. Não apague produtos ou edições do usuário. Registre as versões e qualquer diferença entre o código testado e a árvore de trabalho.

```bash
HB_REBUILD_PARSER=yes HB_BUILD_CONTRIBS=no HB_BUILD_DYN=no make -j4
export PATH="$PWD/bin/linux/gcc:$PATH"
export HB_AST_PARSER_DIR="$PWD/src/compiler/obj/linux/gcc"
hbtest
python3 -B tests/ast/check_native_syntax.py
python3 -B tests/ast/check_hooks.py
python3 -B tests/ast/check_transactions.py
python3 -B tests/ast/check_session.py
python3 -B tests/ast/check_index_scale.py
```

Consulte as seções 81 e 86–90 do diário. O ensaio anterior usou Bison 3.8.2 e M4 1.4.19. Compare os observadores também com os arquivos versionados do Bison 3.0.2, removendo HB_AST_PARSER_DIR do ambiente deles. Isso sozinho não recompila o Harbour de controle. Para comparar builds completos, use outra árvore limpa com HB_REBUILD_PARSER=no.

Referências históricas em 61191fa: 5.033 verificações no hbtest e 460 de 656 regras numeradas observadas. Em 200 atualizações, medianas de 15,14 ms para 12 módulos e 72,45 ms para 42 módulos do XHB. Prévia HTTP de 177,27 ms em seis medições. Não atribua esses números ao computador de Diego sem medi-los.

Após validar a base, classifique as reduções ainda ausentes pelas tabelas do parser. Separe construções válidas, dependências de perfil, regras internas e recuperação de erros. Priorize risco de perder referências, como no caso NEXT da seção 90. Depois investigue a prévia HTTP e as garantias transacionais. Não altere semântica apenas para elevar cobertura.

## Git

Faça commits pequenos e coerentes das mudanças autorizadas. Confira o destino antes de publicar. Use exclusivamente o fork diegopego/harbour-core e o branch experimental acordado. Nunca publique no upstream nem abra PR para o Harbour original. Não versione conversas pessoais ou exportações da conta. Só gere ZIP quando solicitado.
