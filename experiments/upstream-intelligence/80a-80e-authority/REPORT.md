# HBCI · 12B · Encerramento em 80E

**Decisão experimental parcial.** A instalação privada f60db4754ea6fe9b82bd5b38 mantém ocorrências, vínculos e sessões diretamente documentadas. Retira a interpretação de pilha e a associação estática de classes, com perda mensurável de funcionalidades. Recomendo conservar o congelamento de Diego e decidir separadamente sobre uma descrição de transferências compartilhada pelo Core. Reescrever o interpretador em C deixaria duas autoridades.

Base 884e98b2fa134c1094012f6ac0f50d363fd51736, pacote aa824b7b3b184792289d4ded, compiler 4b1fbdf964b8520ccd3a03d710512e50df682f53. Configuração declarada por Diego, GPT-6.3 Astra, Medium, Standard, sem subagentes. Checkout único, branch experiment/hbci-80a-80e-authority. Nenhuma aplicação real executada. Somente as fixtures sintéticas autorizadas usaram execução isolada.

|Etapa|Aceite|Prova e limite|
|---|---|---|
|80A|Completo no recorte de enumeração|[Censo](results/universe.json) de 877 caminhos, 179 Python. Revisão dirigida das funções e condicionais em [decisões](DECISIONS.md), sem afirmar exaustividade semântica|
|80B|Completo no recorte declarado|[Registro](rules.json) e trava de bytes, consumidores e prazo. Sete controles recusados. Necessária revisão humana para aprovar mudanças de inventário|
|80C|Completo no recorte investigado|[Sonda de tamanho](results/size.txt), emissão, otimização, macrocompilador, PP e VM. Não encontrei transferência estática compartilhável|
|80D|Parcial|[Origem](results/origin.json) e [par instalado](results/pair.json). Constantes nativas, PP direto e retirada de três módulos. Identificação nominal não cobre toda operação dinâmica|
|80E|Parcial|[Diferencial](results/differential.json), [receitas](results/recipes.json) e regressão histórica. Adoção final 11/12. Descoberta independente pendente|

## Antes e depois por consumidor

|ID|Base → ABI 10|Destino|
|---|---|---|
|M01|diagnostics → audit e política usavam números, rename vetava. GCC avalia o enum, audit exibe HB_P_MACROPUSH, dono 21, offset 17, código 40. A fixture desloca para 41. Rename recusa independentemente|Retirado o catálogo duplicado|
|S01|observer → transporte → diagnóstico interpretava operandos. Agora persiste intervalos e código, sem operação inferida|Isolado no histórico|
|S02|value_flow → CLI e cliente calculavam consumo, produção, formais e retorno. value-flow retorna authority.stack|Bloqueado|
|S03|effects → CLI e cliente estimavam caminhos e efeitos. effects retorna authority.stack|Bloqueado|
|S04|native.c → facts e benchmark de B mantêm simulação linear apenas na comparação histórica|Isolado|
|C01|class_operands e project.class_rows → classes e messages. Só seletores observados permanecem, com lacuna de registro|Isolado|
|C02|dispatch perdeu quatro candidatos por nome. Mantém ocorrências e 14 seleções ST do mesmo artefato, inclusive Child/Super, duas alternativas na linha 13 e frame MIDDLE:RESULT com corpo Parent|Bloqueada a resolução estática, junção da sessão preservada|
|N01|CLI, audit e política deixam de usar isidentifier e conversão Python. O cliente repassa texto, política verifica eco. Str, STR e sTr mantêm um sítio. é e a-b deixaram de ser erro de uso e retornam selector.unobserved. Truncamento recusado|Retirada a classificação independente|
|N02|transport.location e argument_location, filtros de consultas e grafo usam a rotina do PP. Os vínculos continuam exigindo decisões oficiais|Retirada a conversão independente no recorte de palavra|
|N03|rename → CLI e cliente. Alert e ADir passam de 11 e 4 edições revisáveis para recusa authority.rebinding. Permanecem 10 e 3 referências|Bloqueado|
|V01|transport usa HB_VS_* avaliados pelo compilador C. variables conserva escopo bruto sem legendas próprias. Uma captura preservada|Retirados os códigos manuais|
|V02|up34_alias_opcode → variables exibe alias observado. fields passa a authority.alias|Isolado o classificador|
|I01, O01|Cliente conserva validação de envelope, paginação e aridade. Emissor e armazenamento preservam IDs e origem. Limite antigo de 31 só no histórico|Interface e observação legítimas|
|D01, D02|Grafo preserva NeverCalled como referência sem execução. Troca AB→AC mantém A e detecta C. B vai de removida a não confirmada. CH invalida o baseline. Build quebrado preserva apenas histórico|Derivações legítimas|
|U01|bridge e native medem layout e relacionam AST C, relocação e link. Evidência restrita à receita e ao formato medido|Bloqueada expansão sem revisão|

O protocolo público v1 mantém os comandos de processo. Consulte [uso](USAGE.md). A instalação continua experimental 0.8.0. Exige reindexação para a ABI privada 10. A remoção de value_flow.py, effects.py e rename.py foi verificada no prefixo limpo. A ausência dos módulos não afeta auditoria, consultas de símbolos ou o grafo. Não há alteração do compilador distribuído, VM ou build legado. As restrições de revisão e integridade não autenticam um manifesto adulterado juntamente com seus hashes.

## Perfis e custos

|Carga|Resultado|
|---|---|
|18 receitas gc0/gc3|Mesmos produtos, diagnósticos, status e projeção lexical contra o controle do marco 20. Falhas previstas fixture-invalida e outer-param|
|Make Core e RTL|[Core](results/core.json) 112/112, 112 reutilizadas, 16.378,310 e 201,789 ms incluindo processo. RTL 74/74 de 112, 38 excluídas, 74 reutilizadas, 4.806,515 e 38,216 ms internos|
|PRG direto gc0|rtl11 3/3, captura e dinâmica 2/2, callback 1/1, trace 2/2. Grafo com ciclos, profundidade, paginação e cliente em processos novos|
|HBP misto e intl|2/2 e 1/1, com reaproveitamento. Len nas linhas 78, 102, 125, 255 e 271. Mesmos 20 códigos de política, inclusive off/audit/warn/block 0/0/0/1, W0003 e produto idênticos. Cobertura estrita indisponível|
|Pacote e adoção|Dois prefixos, atualização, remoção com índice preservado e manifesto repetível. A pergunta sobre registro de GetReadVar perdeu resposta pela retirada C01. [Tarefa inédita roteirizada](results/discovery.json) confirmada via CLI e Harbour após update. HEAD mudou e a primeira consulta corretamente indicou stale|
|[Histórico](results/historical.json)|M19 62/62, contrib 15 aceitos, 58 recusados, 1 excluído em 74 descritores, motivos por caminho. Universo de 301 separado. PP 5+4, semântica 6, link gc0–gc3, VM 3 envios, HRB 3 rotas, 5 falhas de transporte recusadas, compatibilidade, armazenamento, distribuição, recuperação e adoção 12/12|

A cumulativa foi executada por partes. A tentativa inicial no checkout leu uma edição intermediária e foi descartada. A reprodução isolada usou runtime da base, referências mais antigas dos próprios testes e dois instaladores. Após troca do arquivo no host, a combinação do instalador novo com runtime da base produziu 93de723b05aa1bf0b36b113a, conferida pelo cálculo da impressão do pacote. Repetimos 76–80 all com aa824b7b3b184792289d4ded e os controles operacionais finais separadamente. O histórico não atesta paridade completa da ABI 10. Demais falhas e correções em DECISIONS.md.

Uma edição de linhas até resposta levou 163,003 → 166,600 ms. Coleta 0,878 → 1,171 ms, decodificação 0,604 → 1,067 ms, persistência 4,047 → 4,838 ms e transporte 4.400 → 4.259 bytes. Pico dos filhos 28.060 → 28.444 KiB, estado 354.979 → 350.778 bytes. Seis amostras de processo, composição, bytes e inicialização em differential.json. Sem tempo isolado de emissão de eventos ou custo de modelo.

A [matriz histórica 8B](results/matrix.json) repetiu controle, desligado, A, B e C em cinco rotações com dois jobs e cache do SO sem limpeza. Medianas frias de 471,542 / 435,525 / 925,392 / 435,799 / 521,785 ms. Há concorrência com outras suítes. A carga de valores não é comparável após a retirada. Em [auditoria direta](results/cost.json) das quatro unidades do 8B, processos alternados, 0/1/10/100 consultas custaram 0/73,846/726,322/7.324,869 ms na base e 0/70,617/719,868/7.362,220 ms na final. Cada amostra registra ms, bytes, KiB e ms de composição. Ambas encontraram Helper nas linhas 4 e 5. Zero exclui indexação. Sem alegação de ganho. A biblioteca privada acrescenta acoplamento ao PP, GCC, formato de headers e carregador Linux. Headers novos exigem revisão e nova instalação.

## Reprodução e continuidade

Na raiz, com os [pré-requisitos](../76-80-diagnostics/SETUP.md), GNU time e namespaces disponíveis, use um checkout estável. Todos os artefatos de trabalho são temporários.

```bash
lab=experiments/upstream-intelligence/80a-80e-authority
out=$(mktemp -d /tmp/hbci-proof.XXXXXXXX)
"$lab/reproduce.sh" check
"$lab/reproduce.sh" current >"$out/current.json"
"$lab/reproduce.sh" all >"$out/all.json"
```

all inclui current, o controle anterior, o histórico e a matriz. Para isolar histórico use history.sh all, historical ou bench. Não usar diretamente lançadores anteriores que esperam o runtime retirado. Mantenha [pergunta](DISCOVERY.md) separada do [gabarito](DISCOVERY-EXPECTED.md).

Até 95, sob autorização futura, podem prosseguir inventário de APIs oficiais, receitas, proveniência, transporte, visualização, declaração explícita e rastreio de premissas que independam das réplicas. Propagação de confiança por efeitos, verificação de valores e retornos, contratos sobre caminhos e invariantes de despacho dependem de decisões de Diego sobre fontes únicas e evidência de produto. A [dívida](DEBT.md) prioriza esses limites. Nenhuma assinatura inferida. Encerrado em 80E.
