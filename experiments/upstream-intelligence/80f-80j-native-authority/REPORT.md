# HBCI · Ciclo 12C · Encerramento em 80J

**Decisão parcial.** A VM pode compartilhar decisões efetivas de uma chamada em execução. O compilador pode preservar uma declaração de método e o estado anterior a uma otimização. Nenhuma dessas fontes fornece sozinha o fluxo estático entre funções ou o registro comprovado de GetReadVar. Recomendo revisar os três pontos de observação e manter a instalação atual sem sondas.

Base 8d92585d22999081a6802b18de97994b8ffa587b, Core 4b1fbdf964b8520ccd3a03d710512e50df682f53. Branch experiment/hbci-80f-80j-native-authority. Configuração declarada por Diego, GPT-6.3 Astra, Medium, Standard, sem subagentes. [Especificação](SPEC.md) idêntica à raiz no primeiro commit d40fc9d052, blob 25ad19f6eee5957aee5cebd225327db55a343441. Mesmo checkout. Mapa fora da coleta. [Oráculos](ORACLES.md), [matriz dos 17 IDs](MATRIX.md), [decisões e falhas](DECISIONS.md) e [dívida](DEBT.md).

|Etapa|Aceite|Evidência|
|---|---|---|
|80F|Completo no recorte|check e current antes da transição e após as sondas. ABI 10 f60db4754ea6fe9b82bd5b38. Registro, bytes e sete controles negativos preservados|
|80G|Parcial|Pilha, aridade e transferências observadas em ST. Sem cobertura estática de caminhos, variádicos ou indireções em geral|
|80H|Completo no recorte dinâmico gc0|Mesmos resultados em PRGs separados e numa unidade, identidade conferida no ELF de cada sessão. Sem proveniência estática|
|80I|Parcial, recuperação bloqueada|Declaração oficial de GetReadVar com -w3, instalação em fixture independente. Consulta original continua sem prova|
|80J|Parcial|Controle desligado idêntico, alteração do produtor acompanhada e traços incompletos recusados. Adoção 11/12. Descoberta independente pendente|

## Evidência e primeiro elo ausente

**Estática.** A consulta instalada de adoção aceita src/rtl/tgetlist.prg e retorna zero linhas, cobertura parcial e authority.class_registration. O [resultado bruto reduzido](results/regression.json) inclui a pergunta, configuração e estado. Em queries.py 401–414 a própria ABI 10 bloqueia classes, fields, rename, effects e value-flow. A instalação limpa rejeitou manifestos incompatíveis e não continha os três módulos retirados. A fonte mostra METHOD na linha 89, uso na 750 e corpo na 755. A expansão emitida pelo PP localiza candidatos. Não resolve o receptor.

**Decisões do compilador.** [Comparação estática](results/static.json) com referência oficial recompilada, original privado, desligado e ligado. hb_compMethodAdd ligou HBGETLIST e GETREADVAR na linha 89 em -w3. Em -w1 o registro de declaração não foi criado. O compilador emitiu a função nos dois perfis. Não transferir o resultado de -w3 ao perfil da consulta. As declarações de Parent e Child foram observadas nas linhas 7 e 12 da fixture. Falta um vínculo oficial da declaração com o símbolo registrado e sua implementação. A [análise do produtor](DECISIONS.md) separa declaração, entrada no catálogo e instalação.

**Antes de perder informação.** No ramo tomado de hb_p_functionshort, CALLERTWO tinha bytes 12 e 110 no deslocamento 15 e seguinte. O produtor escreveu 20 e removeu a operação de retorno explícita. A entrada de genc recebeu comprimento final 14. O offset anterior já está fora desse intervalo. Suprimindo somente essa otimização no produtor, desapareceram os dois eventos de reescrita, CALLERTWO e COUNTARGS passaram de 14 e 12 para 15 e 13 bytes, mudou o C e a sessão passou de 841 para 857 eventos com saída igual. Não há tabela no leitor para prever a substituição. Conservar a decisão no momento da transformação é viável. Falta identificar cada expressão durante compactação, inclusive blocos e expansões PP.

**Produto.** [Resultados nativos](results/native.json) guardam hashes de fontes, patch, compiladores, objeto da VM, C, mapa, ELF e fluxo bruto. O ELF gc0 separado ligado à sonda tem SHA-256 28a79b8d11b4b6cd03b7fbd49a553bb1278f27e817d6e6b882b1bbd42f6a13f4. Os endereços de Main, MyFunc e MyFunc1 no frame coincidem com nm nesse produto sem PIE. Essa conferência vale para funções globais selecionadas da fixture. Não resolve por unicidade, não vincula um callback arbitrário nem prova o corpo de um envio. Nenhum projeto real executado.

**Execução.** Oráculo aritmético e executável original deram 1, 2 e 22. Na sessão split.on, frame 11, o evento 144 gravou 1 em i7, distinto do outro 1 em i5 no evento 130. A leitura 151 copiou para i8, presente no frame 12 e lido em 165 para i12, presente no frame 13. A leitura 188, posterior ao teste de ramo, alimentou a soma 193. O destino coincide com o primeiro operando i17. A altura caiu de 17 para 16. Apenas a altura não identificaria nenhum desses itens.

Os movimentos 196 e 201 atravessam i19, item de retorno, para i15. A escrita 205 guarda 2 em x (i20). A leitura 210 e movimentos 213 e 218 retornam por i19 até i4. A escrita 222 guarda 2 em a (i21), a leitura 227 alimenta a soma 232 com 20 e a escrita 236 registra 22. Os mesmos endereços reaparecem em outros papéis. A verificação combina frame, pai, operação, cópia, janela de vida e armazenamento na sequência revisada. Não há identificador imutável de valor nem prova de todas as escritas possíveis. A outra chamada passa por CallerTwo, frames 14 e 15. A entrada negativa retorna 9. O ramo Unseen foi emitido e não observado.

|Recorte de execução|Observado|Primeira lacuna|
|---|---|---|
|CountArgs, DO, passagem por valor|0, 3, 3 parâmetros. Omissão interna e NIL explícito produzem as mesmas contagens|Origem sintática já perdida. Sem mapa geral de argumentos extras ou macro|
|Change, duas referências locais e duas estáticas|Leituras resolvem um mesmo destino por chamada. Escritas produzem 3 e 9 ao fim|Sem prova de alias para outro caminho ou objeto|
|104 e 76|Duas subidas 14→15→16, depois em outro sítio 14→12. Banco DBF sintético lido como 17|Falta ligar a operação à criação da referência ou ao sucesso da gravação física|
|Bloco e erro|Eval somou 1 e 3. Bad recebeu string, entrou no bloco de erro, ação pendente e recuperação com caught|Sem identidade geral de fechamento ou retorno normal no erro|
|Classes|Parent id 4 instalou Result com __msgEvalInline, Child id 6 com CHILD_RESULT. Middle id 5 tem SUPER. Saídas 5, 6 e 99 para o homônimo livre|Instalação não é seleção. As 14 seleções do controle 12B são de outro artefato. Nenhuma atesta o registro real|
|gc3|Mesmo stdout, 347 eventos contra 841 no gc0 separado|Chamadas xvm não passam necessariamente pelo laço interpretado. Sem certificação da cadeia por PC|

## Protocolo, custo e paridade

v1 privado em stderr, sessão aleatória, hash externo do produto, sequência, frame, evento e campos. Início ST e fim com profundidade zero. observe.decode verifica aninhamento e continuidade. Em transfers, cada linha tem sequência, frame, contexto, evento e argumentos. Contexto contém operação, offset, opcode, linha da VM, alturas antes e depois e pedido de ação. special acrescenta origem de código. iN representa endereço pseudonimizado por sessão e ?0 indica valor não coletado. Eventos do compilador têm canal lógico 12C por processo. São separados antes da comparação de diagnósticos. Nenhum protocolo público mudou.

Recusados vazio, fim ausente, perda, duplicação, reordenação, sessão, artefato e versão incompatíveis, armazenamento trocado e lacunas de leitura, movimento ou escrita. O ensaio não autentica produtor malicioso, limita profundidade a 255 e não atende MT. Somente fixtures em unshare e bwrap, rede isolada, ambiente limpo, biblioteca e executável somente leitura, trabalho em tmpfs. Não usar o formato textual como transporte de dados arbitrários.

Amostras em ms na ordem original / desligado / ligado. Um job, cache do SO sem limpeza, concorrência com regressões. Geração inclui processo e leitura de C, link inclui compilação C via hbmk2, incremental é nova chamada -inc sem mudança após -rebuild, execução inclui isolamento e validação do transporte. Sem alegação de ganho.

|Perfil|Geração C|Link frio|Incremental|Execução|Traço ligado em bytes|
|---|---|---|---|---|---|
|Separado gc0|3,692 / 3,535 / 3,637|272,075 / 278,397 / 278,680|5,736 / 5,696 / 5,982|5,665 / 5,532 / 8,165|111121|
|Único gc0|1,075 / 1,128 / 1,465|228,228 / 225,416 / 232,941|5,457 / 5,470 / 5,770|5,706 / 5,663 / 8,034|111565|
|Separado gc3|3,586 / 3,683 / 3,689|296,621 / 305,613 / 296,900|11,732 / 11,744 / 11,773|5,891 / 5,817 / 6,965|46378|
|Classes gc0|2,206 / 2,449 / 2,438|231,232 / 228,416 / 227,913|5,711 / 5,978 / 5,690|5,842 / 6,185 / 14,301|405653|

Pico dos filhos de run.py 55.980 KiB. ELF separado 1.263.600 para 1.268.216 bytes. Compilador, objeto ST e quatro ELF idênticos entre original e desligado com workdir fixo. Nenhum evento nos controles. C, PPO onde coletado, diagnósticos inclusive E0020 e stdout equivalentes nos perfis comparáveis. O custo da emissão isolada e o custo do modelo não foram medidos.

## Regressão e custo instalado

[Dois prefixos ABI 10 e histórico](results/regression.json). As duas execuções de current preservaram as 18 receitas, inclusive os erros esperados fixture-invalida e outer-param. Mesmos status, perfis e projeções lexicais por receita de [80E](../80a-80e-authority/results/recipes.json). O gabarito de adoção permaneceu intacto.

|Carga|Evidência e limite|
|---|---|
|Make Core|112/112 e 112 reaproveitadas, 17.069,718 / 226,105 ms e 14.145,672 / 177,032 ms incluindo processo. Estado final 68.642.799 bytes|
|Make RTL|74 de 112, 38 excluídas, 74 reaproveitadas. 4.811,535 / 32,758 e 4.667,795 / 33,462 ms internos|
|PRGs diretos|Alert e ADir com 10 e 3 referências. Captura, macro, referência sem chamada, ciclos, profundidade, paginação e cliente preservados. 14 seleções ST instaladas contra zero candidatos estáticos|
|HBP misto e intl|2/2 e 1/1, mesmos 20 códigos, política off/audit/warn/block 0/0/0/1. Mudança CH invalida, falha E0020 conserva só geração histórica. Manifesto de distribuição repetível|
|Adoção ABI 10|Core, contrib/hbnf, utils/hbtest e aplicação sintética. 11/12, única divergência no registro. [Exemplo novo](USAGE.md) confirmou 301, 318 e 337 por CLI e cliente em 77,239 e 152,159 ms, 3.119 bytes cada. Descoberta roteirizada|
|Histórico compatível|M19 62/62, contrib 15 aceitos, 58 recusados, 1 excluído de 74 descritores com razões por caminho. Universo anterior de 301 separado, sem nova enumeração. Semântica 6, PP 5+4, link gc0–gc3, VM 3 envios, HRB 3 rotas, 5 mutações rejeitadas, integridade de armazenamento e recuperação, rollback, distribuição e adoção 12/12|

A matriz de receitas não equivale a uma validação da sonda em toda combinação de HBP, HBM, HBC e Make. Opções e dependências herdadas só valem nos perfis em que entraram na receita. A sonda nova cobre PRG direto e link pelo hbmk2. O histórico mantém runtime e política antigos em montagens temporárias. Nenhum resultado antigo devolve autoridade ao pacote atual.

Edição de linha até resposta 163,094 / 154,146 ms. Coleta 1,165 / 0,945, decode 1,279 / 1,021, persistência 4,516 / 4,424 ms, transporte 4.267 bytes. Estado 350.799 bytes, pico dos filhos 28.332 / 28.188 KiB. Seis amostras por instalação de inicialização, consulta em processo, composição e bytes. Auditoria direta de quatro unidades, 0/1/10/100 consultas na repetição 0 / 69,570 / 702,210 / 7.087,471 ms sem índice. Não comparar essa pergunta com a carga de fluxo de valores da [matriz histórica 8B](results/matrix.json).

A matriz histórica executou cinco rotações com dois jobs e cache do SO sem limpeza. Medianas frias em ms de controle, desligado, A, B e C foram 259,451 / 259,334 / 397,892 / 265,070 / 272,256. Houve concorrência com outras suítes. Os perfis B e C permanecem históricos.

## Reprodução

Na raiz, com os [pré-requisitos](../76-80-diagnostics/SETUP.md), GNU time, binutils, patch, bibliotecas de desenvolvimento e namespaces disponíveis. Não mudar HEAD durante consultas.

```bash
lab=experiments/upstream-intelligence/80f-80j-native-authority
out=$(mktemp -d /tmp/hbci-proof.XXXXXXXX)
"$lab/reproduce.sh" check
"$lab/reproduce.sh" native >"$out/native.json"
"$lab/reproduce.sh" current >"$out/current.json"
"$lab/reproduce.sh" all >"$out/all.json"
```

check valida o congelamento. native recompila, testa os quatro perfis, o mutante e a tarefa instalada. current acrescenta check e current de 12B com SPEC montada. all acrescenta history.sh historical, all e bench. O fechamento executou all por componentes. Os resultados preservam duas amostras de current e uma rodada nativa, com repetição dos controles de perda individual. Uma chamada única do lançador não agrega duas instalações. Manter [guia neutro](SETUP.md), pergunta e gabarito separados. Nenhuma sessão independente foi simulada.

## Continuidade somente sob nova autorização

|Etapa|Pode começar com fatos existentes|Bloqueio|
|---|---|---|
|81|Inventário de arquivos físicos, perfis, manifesto externo e recusas explícitas por identidade|Propagar autorização por expansão, alias ou efeito não resolvido|
|82|Identificar versão, artefato, receita e interface declarada, testar recusa por substituição|Certificar campo dinâmico, HRB ou callback sem provedor efetivo|
|83|Registrar premissa declarada, checagem observada e proveniência separadas|Promover hipótese transitiva ou certificar retorno sem cadeia completa|
|84|Fixtures isoladas e observações de referência, bloco, PRIVATE e área|Prova geral de escape, efeitos residuais e todos os ramos|
|85|Inventário e revogação sobre dependências documentadas, impacto parcial explícito|Impacto exaustivo, determinação de pureza e pragma sem evidência e decisão de Diego|

Mantêm-se os bloqueios de 86–95 em verificação de valores, contratos e invariantes dependentes. Sem inferência de tipos. Recomendo preservar a ABI 10 e descartar a instalação das sondas no produto. Revisar com Diego identidade de expressão antes da otimização, declaração por perfil e transporte de sessão. Reversão por descarte do diretório privado. Nenhuma migração de usuário ou mudança no build distribuído. Encerrado em 80J.
